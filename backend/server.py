from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Form, UploadFile, File
from fastapi.responses import FileResponse, JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import bcrypt
from jose import JWTError, jwt
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
import tempfile

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT configuration
SECRET_KEY = "uma_textiles_secret_key_2025"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 24 hours

# Shop Information
SHOP_INFO = {
    "name": "UMA TEXTILES",
    "tagline": "Quality clothing for All Women, Men and Children is available at best prices",
    "address": "Tellur Main Road, Kulathumedu, Ussoor - 632 105",
    "gst_number": "33AAGFU4428E1ZD",
    "phone_numbers": ["+91 7904537250", "+91 9600890470"]
}

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Security
security = HTTPBearer()

# Models
class Admin(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AdminLogin(BaseModel):
    username: str
    password: str

class AdminResponse(BaseModel):
    id: str
    username: str
    created_at: datetime

class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    quantity: int
    price: float
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProductCreate(BaseModel):
    name: str
    quantity: int
    price: float

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[int] = None
    price: Optional[float] = None

class BillItem(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    price_per_unit: float
    total: float

class Bill(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    bill_number: str
    customer_name: str
    mobile_number: str
    items: List[BillItem]
    subtotal: float
    discount_type: str  # "percentage" or "amount"
    discount_value: float
    net_total: float
    date_time: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BillCreate(BaseModel):
    customer_name: str
    mobile_number: str
    items: List[BillItem]
    discount_type: str = "percentage"
    discount_value: float = 0.0

class BillUpdate(BaseModel):
    customer_name: Optional[str] = None
    mobile_number: Optional[str] = None
    items: Optional[List[BillItem]] = None
    discount_type: Optional[str] = None
    discount_value: Optional[float] = None

# Helper functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(data: dict):
    to_encode = data.copy()
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        admin = await db.admins.find_one({"username": username})
        if admin is None:
            raise HTTPException(status_code=401, detail="Admin not found")
        return AdminResponse(**admin)
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

async def generate_bill_number():
    now = datetime.now()
    date_prefix = now.strftime("%d%m")  # DDMM format
    
    # Find the highest bill number for today
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
    
    latest_bill = await db.bills.find_one(
        {"date_time": {"$gte": today_start, "$lte": today_end}},
        sort=[("bill_number", -1)]
    )
    
    if latest_bill and latest_bill["bill_number"].startswith(date_prefix):
        last_sequence = int(latest_bill["bill_number"][4:])  # Get sequence after DDMM
        new_sequence = last_sequence + 1
    else:
        new_sequence = 1
    
    return f"{date_prefix}{new_sequence:02d}"

def generate_pdf_bill(bill_data: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=1*inch)
    styles = getSampleStyleSheet()
    story = []
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        spaceAfter=12,
        alignment=TA_CENTER,
        textColor=colors.darkblue
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=6,
        alignment=TA_CENTER
    )
    
    # Shop header
    story.append(Paragraph(SHOP_INFO["name"], title_style))
    story.append(Paragraph(SHOP_INFO["tagline"], subtitle_style))
    story.append(Paragraph(SHOP_INFO["address"], subtitle_style))
    story.append(Paragraph(f"GST No: {SHOP_INFO['gst_number']}", subtitle_style))
    story.append(Paragraph(f"Ph: {', '.join(SHOP_INFO['phone_numbers'])}", subtitle_style))
    story.append(Spacer(1, 20))
    
    # Bill details
    bill_details = [
        ['Bill No:', bill_data['bill_number'], 'Date:', bill_data['date_time'].strftime('%d-%m-%Y %I:%M %p')],
        ['Customer:', bill_data['customer_name'], 'Mobile:', bill_data['mobile_number']]
    ]
    
    bill_table = Table(bill_details, colWidths=[1*inch, 2*inch, 1*inch, 2*inch])
    bill_table.setStyle(TableStyle([
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(bill_table)
    story.append(Spacer(1, 20))
    
    # Items table
    items_data = [['S.No', 'Item Name', 'Qty', 'Rate', 'Amount']]
    for i, item in enumerate(bill_data['items'], 1):
        items_data.append([
            str(i),
            item['product_name'][:20],  # Truncate long names
            str(item['quantity']),
            f"₹{item['price_per_unit']:.2f}",
            f"₹{item['total']:.2f}"
        ])
    
    items_table = Table(items_data, colWidths=[0.5*inch, 3*inch, 0.8*inch, 1*inch, 1.2*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 20))
    
    # Totals
    totals_data = [
        ['Subtotal:', f"₹{bill_data['subtotal']:.2f}"],
        [f"Discount ({bill_data['discount_type']}):", f"₹{bill_data['subtotal'] - bill_data['net_total']:.2f}"],
        ['Net Total:', f"₹{bill_data['net_total']:.2f}"]
    ]
    
    totals_table = Table(totals_data, colWidths=[4*inch, 2*inch])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('LINEBELOW', (0, -1), (-1, -1), 2, colors.black),
    ]))
    story.append(totals_table)
    story.append(Spacer(1, 40))
    
    # Signature
    story.append(Paragraph("Authorized Signature: _________________", styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

# Initialize admin user
async def init_admin():
    admin_exists = await db.admins.find_one({"username": "admin"})
    if not admin_exists:
        admin = Admin(
            username="admin",
            password_hash=hash_password("admin123")
        )
        await db.admins.insert_one(admin.dict())
        print("Default admin created: username=admin, password=admin123")

# Authentication endpoints
@api_router.post("/auth/login")
async def login(admin_data: AdminLogin):
    admin = await db.admins.find_one({"username": admin_data.username})
    if not admin or not verify_password(admin_data.password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": admin["username"]})
    return {"access_token": access_token, "token_type": "bearer", "admin": AdminResponse(**admin)}

@api_router.get("/auth/me", response_model=AdminResponse)
async def get_me(current_admin: AdminResponse = Depends(get_current_admin)):
    return current_admin

# Product endpoints
@api_router.post("/products", response_model=Product)
async def create_product(product: ProductCreate, current_admin: AdminResponse = Depends(get_current_admin)):
    # Check if product already exists
    existing = await db.products.find_one({"name": product.name})
    if existing:
        raise HTTPException(status_code=400, detail="Product already exists")
    
    product_obj = Product(**product.dict())
    await db.products.insert_one(product_obj.dict())
    return product_obj

@api_router.get("/products", response_model=List[Product])
async def get_products(current_admin: AdminResponse = Depends(get_current_admin)):
    products = await db.products.find().to_list(1000)
    return [Product(**product) for product in products]

@api_router.get("/products/low-stock")
async def get_low_stock_products(current_admin: AdminResponse = Depends(get_current_admin)):
    products = await db.products.find({"quantity": {"$lt": 10}}).to_list(1000)
    return [Product(**product) for product in products]

@api_router.put("/products/{product_id}", response_model=Product)
async def update_product(product_id: str, product_update: ProductUpdate, current_admin: AdminResponse = Depends(get_current_admin)):
    existing = await db.products.find_one({"id": product_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    
    update_data = {k: v for k, v in product_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    await db.products.update_one({"id": product_id}, {"$set": update_data})
    updated_product = await db.products.find_one({"id": product_id})
    return Product(**updated_product)

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    result = await db.products.delete_one({"id": product_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# Bill endpoints
@api_router.post("/bills", response_model=Bill)
async def create_bill(bill_data: BillCreate, current_admin: AdminResponse = Depends(get_current_admin)):
    # Validate stock availability
    for item in bill_data.items:
        product = await db.products.find_one({"id": item.product_id})
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_name} not found")
        if product["quantity"] < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {item.product_name}. Available: {product['quantity']}")
    
    # Calculate totals
    subtotal = sum(item.total for item in bill_data.items)
    if bill_data.discount_type == "percentage":
        discount_amount = subtotal * (bill_data.discount_value / 100)
    else:
        discount_amount = bill_data.discount_value
    
    net_total = subtotal - discount_amount
    
    # Generate bill number
    bill_number = await generate_bill_number()
    
    # Create bill
    bill = Bill(
        bill_number=bill_number,
        customer_name=bill_data.customer_name,
        mobile_number=bill_data.mobile_number,
        items=bill_data.items,
        subtotal=subtotal,
        discount_type=bill_data.discount_type,
        discount_value=bill_data.discount_value,
        net_total=net_total
    )
    
    # Update stock
    for item in bill_data.items:
        await db.products.update_one(
            {"id": item.product_id},
            {"$inc": {"quantity": -item.quantity}}
        )
    
    await db.bills.insert_one(bill.dict())
    return bill

@api_router.get("/bills", response_model=List[Bill])
async def get_bills(current_admin: AdminResponse = Depends(get_current_admin)):
    bills = await db.bills.find().sort("date_time", -1).to_list(1000)
    return [Bill(**bill) for bill in bills]

@api_router.get("/bills/search")
async def search_bills(query: str, current_admin: AdminResponse = Depends(get_current_admin)):
    bills = await db.bills.find({
        "$or": [
            {"customer_name": {"$regex": query, "$options": "i"}},
            {"bill_number": {"$regex": query, "$options": "i"}}
        ]
    }).sort("date_time", -1).to_list(1000)
    return [Bill(**bill) for bill in bills]

@api_router.put("/bills/{bill_id}", response_model=Bill)
async def update_bill(bill_id: str, bill_update: BillUpdate, current_admin: AdminResponse = Depends(get_current_admin)):
    existing_bill = await db.bills.find_one({"id": bill_id})
    if not existing_bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    # Restore old stock quantities
    for item in existing_bill["items"]:
        await db.products.update_one(
            {"id": item["product_id"]},
            {"$inc": {"quantity": item["quantity"]}}
        )
    
    # Update bill data
    update_data = {k: v for k, v in bill_update.dict().items() if v is not None}
    
    if "items" in update_data:
        # Validate new stock availability
        for item in update_data["items"]:
            product = await db.products.find_one({"id": item.product_id})
            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item.product_name} not found")
            if product["quantity"] < item.quantity:
                raise HTTPException(status_code=400, detail=f"Insufficient stock for {item.product_name}. Available: {product['quantity']}")
        
        # Recalculate totals
        subtotal = sum(item.total for item in update_data["items"])
        discount_type = update_data.get("discount_type", existing_bill["discount_type"])
        discount_value = update_data.get("discount_value", existing_bill["discount_value"])
        
        if discount_type == "percentage":
            discount_amount = subtotal * (discount_value / 100)
        else:
            discount_amount = discount_value
        
        update_data["subtotal"] = subtotal
        update_data["net_total"] = subtotal - discount_amount
        
        # Update stock with new quantities
        for item in update_data["items"]:
            await db.products.update_one(
                {"id": item.product_id},
                {"$inc": {"quantity": -item.quantity}}
            )
    
    await db.bills.update_one({"id": bill_id}, {"$set": update_data})
    updated_bill = await db.bills.find_one({"id": bill_id})
    return Bill(**updated_bill)

@api_router.delete("/bills/{bill_id}")
async def delete_bill(bill_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    bill = await db.bills.find_one({"id": bill_id})
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    # Restore stock quantities
    for item in bill["items"]:
        await db.products.update_one(
            {"id": item["product_id"]},
            {"$inc": {"quantity": item["quantity"]}}
        )
    
    await db.bills.delete_one({"id": bill_id})
    return {"message": "Bill deleted successfully"}

@api_router.get("/bills/{bill_id}/pdf")
async def download_bill_pdf(bill_id: str, current_admin: AdminResponse = Depends(get_current_admin)):
    bill = await db.bills.find_one({"id": bill_id})
    if not bill:
        raise HTTPException(status_code=404, detail="Bill not found")
    
    # Convert datetime strings back to datetime objects if needed
    if isinstance(bill["date_time"], str):
        bill["date_time"] = datetime.fromisoformat(bill["date_time"].replace("Z", "+00:00"))
    
    pdf_content = generate_pdf_bill(bill)
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(pdf_content)
        tmp_file_path = tmp_file.name
    
    return FileResponse(
        tmp_file_path,
        media_type="application/pdf",
        filename=f"bill_{bill['bill_number']}.pdf"
    )

# Reports endpoints
@api_router.get("/reports/daily")
async def daily_sales_report(date: str, current_admin: AdminResponse = Depends(get_current_admin)):
    try:
        report_date = datetime.strptime(date, "%Y-%m-%d")
        start_date = report_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = report_date.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        bills = await db.bills.find({
            "date_time": {"$gte": start_date, "$lte": end_date}
        }).to_list(1000)
        
        total_sales = sum(bill["net_total"] for bill in bills)
        total_bills = len(bills)
        
        # Items sold summary
        items_sold = {}
        for bill in bills:
            for item in bill["items"]:
                if item["product_name"] in items_sold:
                    items_sold[item["product_name"]]["quantity"] += item["quantity"]
                    items_sold[item["product_name"]]["total_value"] += item["total"]
                else:
                    items_sold[item["product_name"]] = {
                        "quantity": item["quantity"],
                        "total_value": item["total"]
                    }
        
        return {
            "date": date,
            "total_sales": total_sales,
            "total_bills": total_bills,
            "bills": [Bill(**bill) for bill in bills],
            "items_sold": items_sold
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

@api_router.get("/reports/monthly")
async def monthly_sales_report(year: int, month: int, current_admin: AdminResponse = Depends(get_current_admin)):
    try:
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timezone.utc.localize(datetime.min).utcoffset()
        else:
            end_date = datetime(year, month + 1, 1) - timezone.utc.localize(datetime.min).utcoffset()
        
        bills = await db.bills.find({
            "date_time": {"$gte": start_date, "$lt": end_date}
        }).to_list(1000)
        
        total_sales = sum(bill["net_total"] for bill in bills)
        total_bills = len(bills)
        
        # Items sold summary
        items_sold = {}
        for bill in bills:
            for item in bill["items"]:
                if item["product_name"] in items_sold:
                    items_sold[item["product_name"]]["quantity"] += item["quantity"]
                    items_sold[item["product_name"]]["total_value"] += item["total"]
                else:
                    items_sold[item["product_name"]] = {
                        "quantity": item["quantity"],
                        "total_value": item["total"]
                    }
        
        return {
            "year": year,
            "month": month,
            "total_sales": total_sales,
            "total_bills": total_bills,
            "bills": [Bill(**bill) for bill in bills],
            "items_sold": items_sold
        }
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid year or month")

@api_router.get("/shop-info")
async def get_shop_info():
    return SHOP_INFO

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    await init_admin()

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()