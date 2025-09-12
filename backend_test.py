import requests
import sys
import json
from datetime import datetime, timedelta
import time

class UMATextilesTester:
    def __init__(self, base_url="https://uma-inventory.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.admin_token = None
        self.employee_token = None
        self.current_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_products = []
        self.created_bills = []
        self.created_users = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method, endpoint, data=None, expect_status=200, headers=None):
        """Make HTTP request with error handling"""
        url = f"{self.api_url}/{endpoint}"
        request_headers = {'Content-Type': 'application/json'}
        
        if self.current_token:
            request_headers['Authorization'] = f'Bearer {self.current_token}'
        
        if headers:
            request_headers.update(headers)

        try:
            if method == 'GET':
                response = requests.get(url, headers=request_headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=request_headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=request_headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=request_headers)
            
            success = response.status_code == expect_status
            return success, response
        except Exception as e:
            print(f"Request error: {str(e)}")
            return False, None

    def test_admin_login(self):
        """Test admin authentication"""
        print("\n🔐 Testing Admin Authentication...")
        
        # Test valid admin login
        success, response = self.make_request(
            'POST', 
            'auth/login', 
            {"username": "admin", "password": "admin123"}
        )
        
        if success and response:
            data = response.json()
            if 'access_token' in data and 'user' in data:
                self.admin_token = data['access_token']
                self.current_token = self.admin_token
                user_data = data['user']
                
                # Verify admin role
                is_admin = user_data.get('role') == 'admin'
                self.log_test("Admin Login", True, f"Role: {user_data.get('role')}")
                self.log_test("Admin Role Verification", is_admin, f"User role: {user_data.get('role')}")
                
                # Test /auth/me endpoint
                success, response = self.make_request('GET', 'auth/me')
                if success and response:
                    admin_data = response.json()
                    self.log_test("Get Current User Info", True, f"User: {admin_data.get('username')}, Role: {admin_data.get('role')}")
                else:
                    self.log_test("Get Current User Info", False, "Failed to get user info")
                
                return True
            else:
                self.log_test("Admin Login", False, "No access token or user data in response")
        else:
            self.log_test("Admin Login", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test invalid login
        success, response = self.make_request(
            'POST', 
            'auth/login', 
            {"username": "admin", "password": "wrong"},
            expect_status=401
        )
        self.log_test("Invalid Login Rejection", success, "Correctly rejected invalid credentials")
        
        return False

    def test_product_management(self):
        """Test product CRUD operations"""
        print("\n📦 Testing Product Management...")
        
        if not self.admin_token:
            self.log_test("Product Tests", False, "No authentication token")
            return False
        
        # Ensure we're using admin token
        self.current_token = self.admin_token

        # Test create product
        test_product = {
            "name": f"Test Product {datetime.now().strftime('%H%M%S')}",
            "quantity": 50,
            "price": 299.99
        }
        
        success, response = self.make_request('POST', 'products', test_product, expect_status=201)
        if success and response:
            product_data = response.json()
            self.created_products.append(product_data['id'])
            self.log_test("Create Product", True, f"Product ID: {product_data['id']}")
            
            # Test duplicate product creation
            success, response = self.make_request('POST', 'products', test_product, expect_status=400)
            self.log_test("Duplicate Product Prevention", success, "Correctly prevented duplicate")
            
            # Test get all products
            success, response = self.make_request('GET', 'products')
            if success and response:
                products = response.json()
                self.log_test("Get All Products", True, f"Found {len(products)} products")
                
                # Test update product
                update_data = {"quantity": 25, "price": 199.99}
                success, response = self.make_request('PUT', f'products/{product_data["id"]}', update_data)
                if success:
                    updated_product = response.json()
                    self.log_test("Update Product", True, f"New quantity: {updated_product['quantity']}")
                else:
                    self.log_test("Update Product", False)
                
                # Create low stock product for testing
                low_stock_product = {
                    "name": f"Low Stock Item {datetime.now().strftime('%H%M%S')}",
                    "quantity": 5,  # Below 10 threshold
                    "price": 99.99
                }
                success, response = self.make_request('POST', 'products', low_stock_product, expect_status=201)
                if success:
                    low_stock_data = response.json()
                    self.created_products.append(low_stock_data['id'])
                    
                    # Test low stock endpoint
                    success, response = self.make_request('GET', 'products/low-stock')
                    if success and response:
                        low_stock_products = response.json()
                        found_low_stock = any(p['id'] == low_stock_data['id'] for p in low_stock_products)
                        self.log_test("Low Stock Detection", found_low_stock, f"Found {len(low_stock_products)} low stock items")
                    else:
                        self.log_test("Low Stock Detection", False)
                
            else:
                self.log_test("Get All Products", False)
        else:
            self.log_test("Create Product", False, f"Status: {response.status_code if response else 'No response'}")
            return False
        
        return True

    def test_user_management(self):
        """Test user management APIs (Admin only)"""
        print("\n👥 Testing User Management...")
        
        if not self.admin_token:
            self.log_test("User Management Tests", False, "No admin authentication token")
            return False
        
        # Ensure we're using admin token
        self.current_token = self.admin_token
        
        # Test create employee user
        test_employee = {
            "username": f"test_employee_{datetime.now().strftime('%H%M%S')}",
            "password": "employee123",
            "role": "employee",
            "full_name": "Test Employee"
        }
        
        success, response = self.make_request('POST', 'users', test_employee, expect_status=201)
        if success and response:
            employee_data = response.json()
            self.created_users.append(employee_data['id'])
            
            # Verify employee role
            is_employee = employee_data.get('role') == 'employee'
            self.log_test("Create Employee User", True, f"User ID: {employee_data['id']}")
            self.log_test("Employee Role Assignment", is_employee, f"Role: {employee_data.get('role')}")
            
            # Test employee login
            success, response = self.make_request(
                'POST', 
                'auth/login', 
                {"username": test_employee["username"], "password": test_employee["password"]}
            )
            if success and response:
                login_data = response.json()
                if 'access_token' in login_data:
                    self.employee_token = login_data['access_token']
                    employee_user_data = login_data['user']
                    self.log_test("Employee Login", True, f"Role: {employee_user_data.get('role')}")
                else:
                    self.log_test("Employee Login", False, "No access token")
            else:
                self.log_test("Employee Login", False)
            
            # Test get all users (Admin only)
            success, response = self.make_request('GET', 'users')
            if success and response:
                users = response.json()
                found_employee = any(u['id'] == employee_data['id'] for u in users)
                self.log_test("Get All Users", True, f"Found {len(users)} users")
                self.log_test("Employee in User List", found_employee, "Employee found in user list")
            else:
                self.log_test("Get All Users", False)
            
            # Test get specific user
            success, response = self.make_request('GET', f'users/{employee_data["id"]}')
            if success and response:
                user_detail = response.json()
                self.log_test("Get Specific User", True, f"User: {user_detail.get('username')}")
            else:
                self.log_test("Get Specific User", False)
            
            # Test update user
            update_data = {"full_name": "Updated Employee Name"}
            success, response = self.make_request('PUT', f'users/{employee_data["id"]}', update_data)
            if success and response:
                updated_user = response.json()
                name_updated = updated_user.get('full_name') == update_data['full_name']
                self.log_test("Update User", name_updated, f"New name: {updated_user.get('full_name')}")
            else:
                self.log_test("Update User", False)
            
        else:
            self.log_test("Create Employee User", False, f"Status: {response.status_code if response else 'No response'}")
            return False
        
        # Test duplicate username prevention
        success, response = self.make_request('POST', 'users', test_employee, expect_status=400)
        self.log_test("Duplicate Username Prevention", success, "Correctly prevented duplicate username")
        
        return True

    def test_role_based_access_control(self):
        """Test role-based access control"""
        print("\n🔒 Testing Role-Based Access Control...")
        
        if not self.employee_token:
            self.log_test("RBAC Tests", False, "No employee token available")
            return False
        
        # Switch to employee token
        self.current_token = self.employee_token
        
        # Test employee cannot access user management
        success, response = self.make_request('GET', 'users', expect_status=403)
        self.log_test("Employee Cannot Access User Management", success, "Correctly denied access")
        
        # Test employee cannot create users
        test_user = {
            "username": "should_fail",
            "password": "password123",
            "role": "employee"
        }
        success, response = self.make_request('POST', 'users', test_user, expect_status=403)
        self.log_test("Employee Cannot Create Users", success, "Correctly denied user creation")
        
        # Test employee can read products
        success, response = self.make_request('GET', 'products')
        self.log_test("Employee Can Read Products", success, "Employee has read access to products")
        
        # Test employee cannot create products
        test_product = {
            "name": "Should Fail Product",
            "quantity": 10,
            "price": 100.0
        }
        success, response = self.make_request('POST', 'products', test_product, expect_status=403)
        self.log_test("Employee Cannot Create Products", success, "Correctly denied product creation")
        
        # Test employee can create bills
        if self.created_products:
            # Get products first
            self.current_token = self.admin_token  # Switch to admin to get products
            success, response = self.make_request('GET', 'products')
            if success and response:
                products = response.json()
                if products:
                    test_product = products[0]
                    
                    # Switch back to employee
                    self.current_token = self.employee_token
                    
                    test_bill = {
                        "customer_name": "Employee Test Customer",
                        "mobile_number": "9876543210",
                        "items": [{
                            "product_id": test_product['id'],
                            "product_name": test_product['name'],
                            "quantity": 1,
                            "price_per_unit": test_product['price'],
                            "total": test_product['price']
                        }],
                        "discount_type": "percentage",
                        "discount_value": 0.0
                    }
                    
                    success, response = self.make_request('POST', 'bills', test_bill, expect_status=201)
                    if success and response:
                        bill_data = response.json()
                        self.created_bills.append(bill_data['id'])
                        self.log_test("Employee Can Create Bills", True, f"Bill: {bill_data['bill_number']}")
                        
                        # Test employee cannot delete bills
                        success, response = self.make_request('DELETE', f'bills/{bill_data["id"]}', expect_status=403)
                        self.log_test("Employee Cannot Delete Bills", success, "Correctly denied bill deletion")
                    else:
                        self.log_test("Employee Can Create Bills", False)
        
        # Test employee can view reports
        today = datetime.now().strftime("%Y-%m-%d")
        success, response = self.make_request('GET', f'reports/daily?date={today}')
        self.log_test("Employee Can View Reports", success, "Employee has access to reports")
        
        # Switch back to admin token for cleanup
        self.current_token = self.admin_token
        
        return True

    def test_bill_management(self):
        """Test bill CRUD operations and stock updates"""
        print("\n🧾 Testing Bill Management...")
        
        if not self.admin_token or not self.created_products:
            self.log_test("Bill Tests", False, "No authentication token or products")
            return False

        # Get product for billing
        success, response = self.make_request('GET', 'products')
        if not success or not response:
            self.log_test("Bill Tests", False, "Cannot fetch products for billing")
            return False
        
        products = response.json()
        if not products:
            self.log_test("Bill Tests", False, "No products available for billing")
            return False
        
        test_product = products[0]
        original_quantity = test_product['quantity']
        
        # Test create bill
        test_bill = {
            "customer_name": "Test Customer",
            "mobile_number": "9876543210",
            "items": [{
                "product_id": test_product['id'],
                "product_name": test_product['name'],
                "quantity": 2,
                "price_per_unit": test_product['price'],
                "total": 2 * test_product['price']
            }],
            "discount_type": "percentage",
            "discount_value": 10.0
        }
        
        success, response = self.make_request('POST', 'bills', test_bill, expect_status=201)
        if success and response:
            bill_data = response.json()
            self.created_bills.append(bill_data['id'])
            
            # Verify bill number format (DDMM + sequence)
            bill_number = bill_data['bill_number']
            today = datetime.now()
            expected_prefix = today.strftime("%d%m")
            has_correct_format = bill_number.startswith(expected_prefix) and len(bill_number) >= 6
            
            self.log_test("Create Bill", True, f"Bill No: {bill_number}")
            self.log_test("Bill Number Format", has_correct_format, f"Format: {bill_number}")
            
            # Verify stock reduction
            success, response = self.make_request('GET', f'products')
            if success and response:
                updated_products = response.json()
                updated_product = next((p for p in updated_products if p['id'] == test_product['id']), None)
                if updated_product:
                    expected_quantity = original_quantity - 2
                    stock_updated = updated_product['quantity'] == expected_quantity
                    self.log_test("Stock Reduction", stock_updated, 
                                f"Original: {original_quantity}, Current: {updated_product['quantity']}")
                else:
                    self.log_test("Stock Reduction", False, "Product not found after bill creation")
            
            # Test get all bills
            success, response = self.make_request('GET', 'bills')
            if success and response:
                bills = response.json()
                self.log_test("Get All Bills", True, f"Found {len(bills)} bills")
                
                # Test bill search
                success, response = self.make_request('GET', f'bills/search?query={test_bill["customer_name"]}')
                if success and response:
                    search_results = response.json()
                    found_bill = any(b['id'] == bill_data['id'] for b in search_results)
                    self.log_test("Bill Search", found_bill, f"Found {len(search_results)} matching bills")
                else:
                    self.log_test("Bill Search", False)
                
                # Test PDF generation
                success, response = self.make_request('GET', f'bills/{bill_data["id"]}/pdf', headers={'Accept': 'application/pdf'})
                if success and response:
                    is_pdf = response.headers.get('content-type') == 'application/pdf'
                    self.log_test("PDF Generation", is_pdf, f"Content-Type: {response.headers.get('content-type')}")
                else:
                    self.log_test("PDF Generation", False)
                
            else:
                self.log_test("Get All Bills", False)
        else:
            self.log_test("Create Bill", False, f"Status: {response.status_code if response else 'No response'}")
            return False
        
        # Test insufficient stock scenario
        insufficient_bill = {
            "customer_name": "Test Customer 2",
            "mobile_number": "9876543211",
            "items": [{
                "product_id": test_product['id'],
                "product_name": test_product['name'],
                "quantity": 1000,  # More than available stock
                "price_per_unit": test_product['price'],
                "total": 1000 * test_product['price']
            }],
            "discount_type": "amount",
            "discount_value": 50.0
        }
        
        success, response = self.make_request('POST', 'bills', insufficient_bill, expect_status=400)
        self.log_test("Insufficient Stock Prevention", success, "Correctly prevented overselling")
        
        return True

    def test_reports(self):
        """Test sales reports"""
        print("\n📊 Testing Sales Reports...")
        
        if not self.admin_token:
            self.log_test("Reports Tests", False, "No authentication token")
            return False
        
        # Ensure we're using admin token
        self.current_token = self.admin_token

        # Test daily report
        today = datetime.now().strftime("%Y-%m-%d")
        success, response = self.make_request('GET', f'reports/daily?date={today}')
        if success and response:
            daily_report = response.json()
            self.log_test("Daily Report", True, 
                        f"Sales: ₹{daily_report.get('total_sales', 0)}, Bills: {daily_report.get('total_bills', 0)}")
        else:
            self.log_test("Daily Report", False)
        
        # Test monthly report
        now = datetime.now()
        success, response = self.make_request('GET', f'reports/monthly?year={now.year}&month={now.month}')
        if success and response:
            monthly_report = response.json()
            self.log_test("Monthly Report", True, 
                        f"Sales: ₹{monthly_report.get('total_sales', 0)}, Bills: {monthly_report.get('total_bills', 0)}")
        else:
            self.log_test("Monthly Report", False)
        
        # Test invalid date format
        success, response = self.make_request('GET', 'reports/daily?date=invalid-date', expect_status=400)
        self.log_test("Invalid Date Handling", success, "Correctly rejected invalid date")
        
        return True

    def test_shop_info(self):
        """Test shop information endpoint"""
        print("\n🏪 Testing Shop Information...")
        
        success, response = self.make_request('GET', 'shop-info')
        if success and response:
            shop_info = response.json()
            required_fields = ['name', 'address', 'gst_number', 'phone_numbers']
            has_all_fields = all(field in shop_info for field in required_fields)
            
            self.log_test("Shop Info", has_all_fields, f"Shop: {shop_info.get('name')}")
            
            # Verify shop details
            expected_name = "UMA TEXTILES"
            expected_gst = "33AAGFU4428E1ZD"
            
            name_correct = shop_info.get('name') == expected_name
            gst_correct = shop_info.get('gst_number') == expected_gst
            
            self.log_test("Shop Name", name_correct, f"Name: {shop_info.get('name')}")
            self.log_test("GST Number", gst_correct, f"GST: {shop_info.get('gst_number')}")
        else:
            self.log_test("Shop Info", False)

    def cleanup(self):
        """Clean up test data"""
        print("\n🧹 Cleaning up test data...")
        
        # Ensure we're using admin token for cleanup
        self.current_token = self.admin_token
        
        # Delete test bills (this will restore stock)
        for bill_id in self.created_bills:
            success, response = self.make_request('DELETE', f'bills/{bill_id}')
            if success:
                print(f"✅ Deleted bill {bill_id}")
            else:
                print(f"❌ Failed to delete bill {bill_id}")
        
        # Delete test products
        for product_id in self.created_products:
            success, response = self.make_request('DELETE', f'products/{product_id}')
            if success:
                print(f"✅ Deleted product {product_id}")
            else:
                print(f"❌ Failed to delete product {product_id}")
        
        # Delete test users
        for user_id in self.created_users:
            success, response = self.make_request('DELETE', f'users/{user_id}')
            if success:
                print(f"✅ Deleted user {user_id}")
            else:
                print(f"❌ Failed to delete user {user_id}")

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting UMA TEXTILES Backend API Tests")
        print(f"🌐 Testing against: {self.base_url}")
        print("=" * 60)
        
        try:
            # Test authentication first
            if not self.test_admin_login():
                print("\n❌ Authentication failed - stopping tests")
                return False
            
            # Test all endpoints
            self.test_user_management()
            self.test_role_based_access_control()
            self.test_product_management()
            self.test_bill_management()
            self.test_reports()
            self.test_shop_info()
            
        except Exception as e:
            print(f"\n💥 Unexpected error during testing: {str(e)}")
        finally:
            # Always cleanup
            if self.admin_token:
                self.cleanup()
        
        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 TEST SUMMARY")
        print(f"Tests Run: {self.tests_run}")
        print(f"Tests Passed: {self.tests_passed}")
        print(f"Tests Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%" if self.tests_run > 0 else "0%")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return True
        else:
            print("⚠️  Some tests failed - check logs above")
            return False

def main():
    tester = UMATextilesTester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())