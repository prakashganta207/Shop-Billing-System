import { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import axios from "axios";
import { Button } from "./components/ui/button";
import { Input } from "./components/ui/input";
import { Label } from "./components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Badge } from "./components/ui/badge";
import { Alert, AlertDescription } from "./components/ui/alert";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "./components/ui/dialog";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "./components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./components/ui/table";
import { Textarea } from "./components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "./components/ui/select";
import { Trash2, Edit, Plus, Search, FileText, Package, ShoppingCart, BarChart3, AlertTriangle, Download, Eye } from "lucide-react";
import { toast, Toaster } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Shop Header Component
const ShopHeader = () => (
  <div className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white py-6 px-4 mb-6">
    <div className="max-w-7xl mx-auto text-center">
      <h1 className="text-3xl font-bold mb-2">UMA TEXTILES</h1>
      <p className="text-blue-100 mb-2">Quality clothing for All Women, Men and Children is available at best prices</p>
      <p className="text-sm text-blue-200 mb-1">Tellur Main Road, Kulathumedu, Ussoor - 632 105</p>
      <p className="text-sm text-blue-200 mb-1">GST No: 33AAGFU4428E1ZD</p>
      <p className="text-sm text-blue-200">Ph: +91 7904537250, +91 9600890470</p>
    </div>
  </div>
);

// Navigation Component
const Navigation = ({ activeTab, setActiveTab, onLogout }) => (
  <div className="bg-white shadow-sm border-b mb-6">
    <div className="max-w-7xl mx-auto px-4">
      <div className="flex justify-between items-center py-4">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="flex-1">
          <TabsList className="grid w-full grid-cols-5">
            <TabsTrigger value="billing" className="flex items-center gap-2">
              <ShoppingCart className="h-4 w-4" />
              Billing
            </TabsTrigger>
            <TabsTrigger value="stock" className="flex items-center gap-2">
              <Package className="h-4 w-4" />
              Stock
            </TabsTrigger>
            <TabsTrigger value="bills" className="flex items-center gap-2">
              <FileText className="h-4 w-4" />
              Saved Bills
            </TabsTrigger>
            <TabsTrigger value="reports" className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4" />
              Reports
            </TabsTrigger>
            <TabsTrigger value="dashboard" className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" />
              Dashboard
            </TabsTrigger>
          </TabsList>
        </Tabs>
        <Button variant="outline" onClick={onLogout} className="ml-4">
          Logout
        </Button>
      </div>
    </div>
  </div>
);

// Login Component
const Login = ({ onLogin }) => {
  const [credentials, setCredentials] = useState({ username: "", password: "" });
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post(`${API}/auth/login`, credentials);
      localStorage.setItem("token", response.data.access_token);
      localStorage.setItem("admin", JSON.stringify(response.data.admin));
      onLogin(response.data.admin);
      toast.success("Login successful!");
    } catch (error) {
      toast.error("Invalid credentials");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <div className="mx-auto mb-4 p-3 bg-blue-100 rounded-full w-fit">
            <ShoppingCart className="h-8 w-8 text-blue-600" />
          </div>
          <CardTitle className="text-2xl font-bold text-gray-800">UMA TEXTILES</CardTitle>
          <CardDescription>Admin Login</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="username">Username</Label>
              <Input
                id="username"
                type="text"
                value={credentials.username}
                onChange={(e) => setCredentials({ ...credentials, username: e.target.value })}
                required
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Password</Label>
              <Input
                id="password"
                type="password"
                value={credentials.password}
                onChange={(e) => setCredentials({ ...credentials, password: e.target.value })}
                required
              />
            </div>
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? "Logging in..." : "Login"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};

// Dashboard Component
const Dashboard = ({ lowStockProducts }) => (
  <div className="space-y-6">
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium">Total Products</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">Loading...</div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium">Low Stock Items</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold text-red-600">{lowStockProducts.length}</div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-sm font-medium">Today's Sales</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-2xl font-bold">₹0.00</div>
        </CardContent>
      </Card>
    </div>

    {lowStockProducts.length > 0 && (
      <Alert className="border-red-200 bg-red-50">
        <AlertTriangle className="h-4 w-4 text-red-600" />
        <AlertDescription className="text-red-800">
          <strong>Low Stock Warning:</strong> {lowStockProducts.length} products have less than 10 units in stock.
        </AlertDescription>
      </Alert>
    )}

    {lowStockProducts.length > 0 && (
      <Card>
        <CardHeader>
          <CardTitle className="text-red-600">Low Stock Products</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Product Name</TableHead>
                <TableHead>Current Stock</TableHead>
                <TableHead>Price</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {lowStockProducts.map((product) => (
                <TableRow key={product.id}>
                  <TableCell>{product.name}</TableCell>
                  <TableCell>
                    <Badge variant="destructive">{product.quantity}</Badge>
                  </TableCell>
                  <TableCell>₹{product.price.toFixed(2)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    )}
  </div>
);

// Stock Management Component
const StockManagement = ({ products, setProducts, fetchProducts }) => {
  const [newProduct, setNewProduct] = useState({ name: "", quantity: 0, price: 0 });
  const [editingProduct, setEditingProduct] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleAddProduct = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const response = await axios.post(`${API}/products`, newProduct, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setProducts([...products, response.data]);
      setNewProduct({ name: "", quantity: 0, price: 0 });
      toast.success("Product added successfully!");
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to add product");
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateProduct = async (productId, updateData) => {
    try {
      const response = await axios.put(`${API}/products/${productId}`, updateData, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setProducts(products.map(p => p.id === productId ? response.data : p));
      setEditingProduct(null);
      toast.success("Product updated successfully!");
    } catch (error) {
      toast.error("Failed to update product");
    }
  };

  const handleDeleteProduct = async (productId) => {
    if (window.confirm("Are you sure you want to delete this product?")) {
      try {
        await axios.delete(`${API}/products/${productId}`, {
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
        });
        setProducts(products.filter(p => p.id !== productId));
        toast.success("Product deleted successfully!");
      } catch (error) {
        toast.error("Failed to delete product");
      }
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Add New Product</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAddProduct} className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <Label htmlFor="productName">Product Name</Label>
              <Input
                id="productName"
                type="text"
                value={newProduct.name}
                onChange={(e) => setNewProduct({ ...newProduct, name: e.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="quantity">Quantity</Label>
              <Input
                id="quantity"
                type="number"
                min="0"
                value={newProduct.quantity}
                onChange={(e) => setNewProduct({ ...newProduct, quantity: parseInt(e.target.value) })}
                required
              />
            </div>
            <div>
              <Label htmlFor="price">Price (₹)</Label>
              <Input
                id="price"
                type="number"
                min="0"
                step="0.01"
                value={newProduct.price}
                onChange={(e) => setNewProduct({ ...newProduct, price: parseFloat(e.target.value) })}
                required
              />
            </div>
            <div className="flex items-end">
              <Button type="submit" disabled={loading} className="w-full">
                <Plus className="h-4 w-4 mr-2" />
                Add Product
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Current Stock</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Product Name</TableHead>
                <TableHead>Quantity</TableHead>
                <TableHead>Price</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {products.map((product) => (
                <TableRow key={product.id}>
                  <TableCell>
                    {editingProduct?.id === product.id ? (
                      <Input
                        value={editingProduct.name}
                        onChange={(e) => setEditingProduct({ ...editingProduct, name: e.target.value })}
                      />
                    ) : (
                      product.name
                    )}
                  </TableCell>
                  <TableCell>
                    {editingProduct?.id === product.id ? (
                      <Input
                        type="number"
                        value={editingProduct.quantity}
                        onChange={(e) => setEditingProduct({ ...editingProduct, quantity: parseInt(e.target.value) })}
                      />
                    ) : (
                      <Badge variant={product.quantity < 10 ? "destructive" : "default"}>
                        {product.quantity}
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell>
                    {editingProduct?.id === product.id ? (
                      <Input
                        type="number"
                        step="0.01"
                        value={editingProduct.price}
                        onChange={(e) => setEditingProduct({ ...editingProduct, price: parseFloat(e.target.value) })}
                      />
                    ) : (
                      `₹${product.price.toFixed(2)}`
                    )}
                  </TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      {editingProduct?.id === product.id ? (
                        <>
                          <Button
                            size="sm"
                            onClick={() => handleUpdateProduct(product.id, editingProduct)}
                          >
                            Save
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setEditingProduct(null)}
                          >
                            Cancel
                          </Button>
                        </>
                      ) : (
                        <>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setEditingProduct(product)}
                          >
                            <Edit className="h-4 w-4" />
                          </Button>
                          <Button
                            size="sm"
                            variant="destructive"
                            onClick={() => handleDeleteProduct(product.id)}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        </>
                      )}
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
};

// Billing Component
const Billing = ({ products }) => {
  const [bill, setBill] = useState({
    customer_name: "",
    mobile_number: "",
    items: [],
    discount_type: "percentage",
    discount_value: 0
  });
  const [loading, setLoading] = useState(false);

  const addItem = () => {
    setBill({ ...bill, items: [...bill.items, { product_id: "", product_name: "", quantity: 1, price_per_unit: 0, total: 0 }] });
  };

  const removeItem = (index) => {
    setBill({ ...bill, items: bill.items.filter((_, i) => i !== index) });
  };

  const updateItem = (index, field, value) => {
    const updatedItems = [...bill.items];
    updatedItems[index][field] = value;
    
    if (field === "product_id") {
      const product = products.find(p => p.id === value);
      if (product) {
        updatedItems[index].product_name = product.name;
        updatedItems[index].price_per_unit = product.price;
      }
    }
    
    if (field === "quantity" || field === "price_per_unit") {
      updatedItems[index].total = updatedItems[index].quantity * updatedItems[index].price_per_unit;
    }
    
    setBill({ ...bill, items: updatedItems });
  };

  const calculateTotals = () => {
    const subtotal = bill.items.reduce((sum, item) => sum + item.total, 0);
    const discountAmount = bill.discount_type === "percentage" 
      ? subtotal * (bill.discount_value / 100)
      : bill.discount_value;
    const netTotal = subtotal - discountAmount;
    
    return { subtotal, discountAmount, netTotal };
  };

  const handleSaveBill = async () => {
    if (!bill.customer_name || !bill.mobile_number || bill.items.length === 0) {
      toast.error("Please fill all required fields");
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/bills`, bill, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      toast.success(`Bill saved successfully! Bill No: ${response.data.bill_number}`);
      setBill({
        customer_name: "",
        mobile_number: "",
        items: [],
        discount_type: "percentage",
        discount_value: 0
      });
    } catch (error) {
      toast.error(error.response?.data?.detail || "Failed to save bill");
    } finally {
      setLoading(false);
    }
  };

  const { subtotal, discountAmount, netTotal } = calculateTotals();

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>New Bill</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <Label htmlFor="customerName">Customer Name *</Label>
              <Input
                id="customerName"
                value={bill.customer_name}
                onChange={(e) => setBill({ ...bill, customer_name: e.target.value })}
                required
              />
            </div>
            <div>
              <Label htmlFor="mobileNumber">Mobile Number *</Label>
              <Input
                id="mobileNumber"
                value={bill.mobile_number}
                onChange={(e) => setBill({ ...bill, mobile_number: e.target.value })}
                required
              />
            </div>
          </div>

          <div className="space-y-4">
            <div className="flex justify-between items-center">
              <h3 className="text-lg font-semibold">Items</h3>
              <Button onClick={addItem}>
                <Plus className="h-4 w-4 mr-2" />
                Add Item
              </Button>
            </div>

            {bill.items.map((item, index) => (
              <div key={index} className="grid grid-cols-1 md:grid-cols-6 gap-4 p-4 border rounded-lg">
                <div>
                  <Label>Product</Label>
                  <Select
                    value={item.product_id}
                    onValueChange={(value) => updateItem(index, "product_id", value)}
                  >
                    <SelectTrigger>
                      <SelectValue placeholder="Select product" />
                    </SelectTrigger>
                    <SelectContent>
                      {products.map((product) => (
                        <SelectItem key={product.id} value={product.id}>
                          {product.name} (Stock: {product.quantity})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Quantity</Label>
                  <Input
                    type="number"
                    min="1"
                    value={item.quantity}
                    onChange={(e) => updateItem(index, "quantity", parseInt(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Price/Unit</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={item.price_per_unit}
                    onChange={(e) => updateItem(index, "price_per_unit", parseFloat(e.target.value))}
                  />
                </div>
                <div>
                  <Label>Total</Label>
                  <Input
                    type="number"
                    value={item.total.toFixed(2)}
                    disabled
                  />
                </div>
                <div className="flex items-end">
                  <Button
                    variant="destructive"
                    size="sm"
                    onClick={() => removeItem(index)}
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <Label>Discount Type</Label>
              <Select
                value={bill.discount_type}
                onValueChange={(value) => setBill({ ...bill, discount_type: value })}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="percentage">Percentage</SelectItem>
                  <SelectItem value="amount">Fixed Amount</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div>
              <Label>Discount Value</Label>
              <Input
                type="number"
                min="0"
                step="0.01"
                value={bill.discount_value}
                onChange={(e) => setBill({ ...bill, discount_value: parseFloat(e.target.value) || 0 })}
              />
            </div>
          </div>

          <div className="bg-gray-50 p-4 rounded-lg space-y-2">
            <div className="flex justify-between">
              <span>Subtotal:</span>
              <span>₹{subtotal.toFixed(2)}</span>
            </div>
            <div className="flex justify-between">
              <span>Discount:</span>
              <span>₹{discountAmount.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-lg font-bold">
              <span>Net Total:</span>
              <span>₹{netTotal.toFixed(2)}</span>
            </div>
          </div>

          <Button onClick={handleSaveBill} disabled={loading} className="w-full">
            {loading ? "Saving..." : "Save Bill"}
          </Button>
        </CardContent>
      </Card>
    </div>
  );
};

// Saved Bills Component
const SavedBills = () => {
  const [bills, setBills] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(false);

  const fetchBills = async () => {
    try {
      const response = await axios.get(`${API}/bills`, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setBills(response.data);
    } catch (error) {
      toast.error("Failed to fetch bills");
    }
  };

  const searchBills = async () => {
    if (!searchQuery.trim()) {
      fetchBills();
      return;
    }

    try {
      const response = await axios.get(`${API}/bills/search?query=${searchQuery}`, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setBills(response.data);
    } catch (error) {
      toast.error("Failed to search bills");
    }
  };

  const downloadBillPDF = async (billId, billNumber) => {
    try {
      const response = await axios.get(`${API}/bills/${billId}/pdf`, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `bill_${billNumber}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      toast.error("Failed to download PDF");
    }
  };

  const deleteBill = async (billId) => {
    if (window.confirm("Are you sure you want to delete this bill?")) {
      try {
        await axios.delete(`${API}/bills/${billId}`, {
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
        });
        fetchBills();
        toast.success("Bill deleted successfully!");
      } catch (error) {
        toast.error("Failed to delete bill");
      }
    }
  };

  useEffect(() => {
    fetchBills();
  }, []);

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Search Bills</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <Input
              placeholder="Search by customer name or bill number..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="flex-1"
            />
            <Button onClick={searchBills}>
              <Search className="h-4 w-4 mr-2" />
              Search
            </Button>
            <Button variant="outline" onClick={fetchBills}>
              Show All
            </Button>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Saved Bills</CardTitle>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Bill Number</TableHead>
                <TableHead>Customer Name</TableHead>
                <TableHead>Mobile</TableHead>
                <TableHead>Date & Time</TableHead>
                <TableHead>Total</TableHead>
                <TableHead>Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {bills.map((bill) => (
                <TableRow key={bill.id}>
                  <TableCell className="font-medium">{bill.bill_number}</TableCell>
                  <TableCell>{bill.customer_name}</TableCell>
                  <TableCell>{bill.mobile_number}</TableCell>
                  <TableCell>
                    {new Date(bill.date_time).toLocaleString('en-IN')}
                  </TableCell>
                  <TableCell>₹{bill.net_total.toFixed(2)}</TableCell>
                  <TableCell>
                    <div className="flex gap-2">
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => downloadBillPDF(bill.id, bill.bill_number)}
                      >
                        <Download className="h-4 w-4" />
                      </Button>
                      <Button
                        size="sm"
                        variant="destructive"
                        onClick={() => deleteBill(bill.id)}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
};

// Reports Component
const Reports = () => {
  const [reportType, setReportType] = useState("daily");
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
  const [selectedMonth, setSelectedMonth] = useState(new Date().getMonth() + 1);
  const [selectedYear, setSelectedYear] = useState(new Date().getFullYear());
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(false);

  const generateReport = async () => {
    setLoading(true);
    try {
      let url;
      if (reportType === "daily") {
        url = `${API}/reports/daily?date=${selectedDate}`;
      } else {
        url = `${API}/reports/monthly?year=${selectedYear}&month=${selectedMonth}`;
      }

      const response = await axios.get(url, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setReportData(response.data);
    } catch (error) {
      toast.error("Failed to generate report");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Generate Sales Report</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div>
              <Label>Report Type</Label>
              <Select value={reportType} onValueChange={setReportType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="daily">Daily Report</SelectItem>
                  <SelectItem value="monthly">Monthly Report</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {reportType === "daily" ? (
              <div>
                <Label>Date</Label>
                <Input
                  type="date"
                  value={selectedDate}
                  onChange={(e) => setSelectedDate(e.target.value)}
                />
              </div>
            ) : (
              <>
                <div>
                  <Label>Month</Label>
                  <Select value={selectedMonth.toString()} onValueChange={(value) => setSelectedMonth(parseInt(value))}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {Array.from({ length: 12 }, (_, i) => (
                        <SelectItem key={i + 1} value={(i + 1).toString()}>
                          {new Date(2000, i).toLocaleString('default', { month: 'long' })}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div>
                  <Label>Year</Label>
                  <Input
                    type="number"
                    value={selectedYear}
                    onChange={(e) => setSelectedYear(parseInt(e.target.value))}
                  />
                </div>
              </>
            )}

            <div className="flex items-end">
              <Button onClick={generateReport} disabled={loading}>
                {loading ? "Generating..." : "Generate Report"}
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {reportData && (
        <Card>
          <CardHeader>
            <CardTitle>
              {reportType === "daily" 
                ? `Daily Report - ${selectedDate}` 
                : `Monthly Report - ${new Date(selectedYear, selectedMonth - 1).toLocaleString('default', { month: 'long', year: 'numeric' })}`
              }
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center p-4 bg-blue-50 rounded-lg">
                <div className="text-2xl font-bold text-blue-600">₹{reportData.total_sales.toFixed(2)}</div>
                <div className="text-sm text-gray-600">Total Sales</div>
              </div>
              <div className="text-center p-4 bg-green-50 rounded-lg">
                <div className="text-2xl font-bold text-green-600">{reportData.total_bills}</div>
                <div className="text-sm text-gray-600">Total Bills</div>
              </div>
              <div className="text-center p-4 bg-purple-50 rounded-lg">
                <div className="text-2xl font-bold text-purple-600">{Object.keys(reportData.items_sold).length}</div>
                <div className="text-sm text-gray-600">Unique Items Sold</div>
              </div>
            </div>

            <div>
              <h3 className="text-lg font-semibold mb-4">Items Sold Summary</h3>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Item Name</TableHead>
                    <TableHead>Quantity Sold</TableHead>
                    <TableHead>Total Value</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {Object.entries(reportData.items_sold).map(([itemName, data]) => (
                    <TableRow key={itemName}>
                      <TableCell>{itemName}</TableCell>
                      <TableCell>{data.quantity}</TableCell>
                      <TableCell>₹{data.total_value.toFixed(2)}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

// Main App Component
function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("dashboard");
  const [products, setProducts] = useState([]);
  const [lowStockProducts, setLowStockProducts] = useState([]);

  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API}/products`, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setProducts(response.data);
    } catch (error) {
      console.error("Failed to fetch products");
    }
  };

  const fetchLowStockProducts = async () => {
    try {
      const response = await axios.get(`${API}/products/low-stock`, {
        headers: { Authorization: `Bearer ${localStorage.getItem("token")}` }
      });
      setLowStockProducts(response.data);
    } catch (error) {
      console.error("Failed to fetch low stock products");
    }
  };

  const checkAuth = async () => {
    const token = localStorage.getItem("token");
    if (token) {
      try {
        const response = await axios.get(`${API}/auth/me`, {
          headers: { Authorization: `Bearer ${token}` }
        });
        setUser(response.data);
      } catch (error) {
        localStorage.removeItem("token");
        localStorage.removeItem("admin");
      }
    }
    setLoading(false);
  };

  const handleLogin = (userData) => {
    setUser(userData);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("admin");
    setUser(null);
  };

  useEffect(() => {
    checkAuth();
  }, []);

  useEffect(() => {
    if (user) {
      fetchProducts();
      fetchLowStockProducts();
    }
  }, [user]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p>Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <ShopHeader />
      <Navigation activeTab={activeTab} setActiveTab={setActiveTab} onLogout={handleLogout} />
      
      <div className="max-w-7xl mx-auto px-4 pb-8">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsContent value="dashboard">
            <Dashboard lowStockProducts={lowStockProducts} />
          </TabsContent>
          <TabsContent value="billing">
            <Billing products={products} />
          </TabsContent>
          <TabsContent value="stock">
            <StockManagement 
              products={products} 
              setProducts={setProducts} 
              fetchProducts={fetchProducts} 
            />
          </TabsContent>
          <TabsContent value="bills">
            <SavedBills />
          </TabsContent>
          <TabsContent value="reports">
            <Reports />
          </TabsContent>
        </Tabs>
      </div>
      
      <Toaster position="top-right" />
    </div>
  );
}

export default App;