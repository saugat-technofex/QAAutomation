"""
Test Data Generator
Follows Single Responsibility Principle - handles test data generation only
"""
import random
import string
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from utils.helpers import Helpers
from utils.logger import Logger


class TestDataGenerator:
    """
    Test data generator utility.
    Follows Interface Segregation Principle - provides specific data generation methods.
    """
    
    def __init__(self):
        """Initialize test data generator."""
        self.helpers = Helpers()
        self.logger = Logger().get_logger()
    
    def generate_user_data(self, prefix: str = "test") -> Dict[str, Any]:
        """
        Generate random user data.
        
        Args:
            prefix: Prefix for generated data
            
        Returns:
            Dictionary with user data
        """
        timestamp = self.helpers.get_timestamp()
        return {
            "username": f"{prefix}_user_{timestamp}",
            "email": self.helpers.generate_random_email(),
            "firstName": f"Test{random.choice(string.ascii_uppercase)}",
            "lastName": f"User{random.choice(string.ascii_uppercase)}",
            "phone": f"+1{random.randint(2000000000, 9999999999)}",
            "password": f"Test@{random.randint(1000, 9999)}",
            "dateOfBirth": self.helpers.get_past_date(days=random.randint(3650, 18250)),
        }
    
    def generate_address_data(self) -> Dict[str, Any]:
        """
        Generate random address data.
        
        Returns:
            Dictionary with address data
        """
        street_numbers = [str(random.randint(1, 9999)), f"{random.randint(1, 999)}-{random.randint(1, 999)}"]
        streets = ["Main St", "Oak Ave", "Park Blvd", "Elm St", "Cedar Ln", "Maple Dr"]
        cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix", "Philadelphia"]
        states = ["NY", "CA", "IL", "TX", "AZ", "PA"]
        
        return {
            "street": f"{random.choice(street_numbers)} {random.choice(streets)}",
            "city": random.choice(cities),
            "state": random.choice(states),
            "zipCode": f"{random.randint(10000, 99999)}",
            "country": "USA"
        }
    
    def generate_product_data(self, category: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate random product data.
        
        Args:
            category: Optional product category
            
        Returns:
            Dictionary with product data
        """
        categories = ["Electronics", "Clothing", "Books", "Home", "Sports", "Toys"]
        products = {
            "Electronics": ["Laptop", "Smartphone", "Tablet", "Headphones", "Camera"],
            "Clothing": ["Shirt", "Pants", "Shoes", "Jacket", "Hat"],
            "Books": ["Novel", "Textbook", "Guide", "Manual", "Dictionary"],
            "Home": ["Furniture", "Appliance", "Decor", "Tool", "Lighting"],
            "Sports": ["Ball", "Racket", "Equipment", "Gear", "Accessory"],
            "Toys": ["Action Figure", "Puzzle", "Game", "Doll", "Vehicle"]
        }
        
        selected_category = category or random.choice(categories)
        product_name = random.choice(products.get(selected_category, ["Product"]))
        
        return {
            "name": f"{product_name} {random.randint(100, 999)}",
            "category": selected_category,
            "price": round(random.uniform(10.0, 1000.0), 2),
            "description": f"Test {product_name} for automation testing",
            "sku": f"SKU-{self.helpers.generate_random_string(8, include_digits=True).upper()}",
            "inStock": random.choice([True, False]),
            "quantity": random.randint(0, 100)
        }
    
    def generate_order_data(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """
        Generate random order data.
        
        Args:
            user_id: Optional user ID
            
        Returns:
            Dictionary with order data
        """
        statuses = ["pending", "processing", "shipped", "delivered", "cancelled"]
        payment_methods = ["credit_card", "debit_card", "paypal", "bank_transfer"]
        
        return {
            "userId": user_id or random.randint(1, 1000),
            "status": random.choice(statuses),
            "totalAmount": round(random.uniform(50.0, 500.0), 2),
            "paymentMethod": random.choice(payment_methods),
            "orderDate": datetime.now().isoformat(),
            "shippingAddress": self.generate_address_data(),
            "items": [
                {
                    "productId": random.randint(1, 100),
                    "quantity": random.randint(1, 5),
                    "price": round(random.uniform(10.0, 100.0), 2)
                } for _ in range(random.randint(1, 3))
            ]
        }
    
    def generate_api_payload(self, payload_type: str, **kwargs) -> Dict[str, Any]:
        """
        Generate API payload based on type.
        
        Args:
            payload_type: Type of payload (user, product, order, etc.)
            **kwargs: Additional parameters
            
        Returns:
            Dictionary with API payload
        """
        generators = {
            "user": self.generate_user_data,
            "product": lambda: self.generate_product_data(kwargs.get("category")),
            "order": lambda: self.generate_order_data(kwargs.get("user_id")),
            "address": self.generate_address_data
        }
        
        generator = generators.get(payload_type.lower())
        if not generator:
            raise ValueError(f"Unknown payload type: {payload_type}")
        
        return generator()
    
    def generate_bulk_data(self, data_type: str, count: int = 10) -> List[Dict[str, Any]]:
        """
        Generate bulk test data.
        
        Args:
            data_type: Type of data to generate
            count: Number of records to generate
            
        Returns:
            List of data dictionaries
        """
        generators = {
            "user": self.generate_user_data,
            "product": self.generate_product_data,
            "order": self.generate_order_data,
            "address": self.generate_address_data
        }
        
        generator = generators.get(data_type.lower())
        if not generator:
            raise ValueError(f"Unknown data type: {data_type}")
        
        return [generator() for _ in range(count)]
    
    def generate_unique_email(self, domain: str = "test.com") -> str:
        """
        Generate unique email address.
        
        Args:
            domain: Email domain
            
        Returns:
            Unique email address
        """
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        random_str = self.helpers.generate_random_string(4, include_digits=False).lower()
        return f"test_{timestamp}_{random_str}@{domain}"
    
    def generate_credit_card(self, card_type: str = "visa") -> Dict[str, Any]:
        """
        Generate test credit card data.
        
        Args:
            card_type: Card type (visa, mastercard, amex)
            
        Returns:
            Dictionary with credit card data
        """
        # Test card numbers (Luhn valid)
        test_cards = {
            "visa": "4111111111111111",
            "mastercard": "5555555555554444",
            "amex": "378282246310005"
        }
        
        card_number = test_cards.get(card_type.lower(), test_cards["visa"])
        expiry_month = random.randint(1, 12)
        expiry_year = datetime.now().year + random.randint(1, 5)
        cvv = random.randint(100, 999)
        
        return {
            "number": card_number,
            "expiryMonth": f"{expiry_month:02d}",
            "expiryYear": str(expiry_year),
            "cvv": str(cvv),
            "cardholderName": f"Test User {self.helpers.generate_random_string(5)}"
        }

