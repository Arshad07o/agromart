-- DynamoDB Table Creation Scripts
-- Note: These are conceptual SQL representations. 
-- In practice, you'll create these tables using AWS CLI, CloudFormation, or AWS Console

-- Products Table
CREATE TABLE agromart-products (
    id VARCHAR(36) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    category VARCHAR(100) NOT NULL,
    description TEXT,
    farmer VARCHAR(255) NOT NULL,
    location VARCHAR(255) NOT NULL,
    inStock BOOLEAN DEFAULT true,
    rating DECIMAL(3,2) DEFAULT 0,
    image_url VARCHAR(500),
    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders Table
CREATE TABLE agromart-orders (
    orderId VARCHAR(36) PRIMARY KEY,
    userId VARCHAR(36) NOT NULL,
    items JSON NOT NULL,
    totalAmount DECIMAL(10,2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pending',
    paymentStatus VARCHAR(50) DEFAULT 'pending',
    shippingAddress JSON NOT NULL,
    paymentMethod VARCHAR(50) DEFAULT 'cod',
    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Inventory Table
CREATE TABLE agromart-inventory (
    productId VARCHAR(36) PRIMARY KEY,
    quantity INTEGER NOT NULL DEFAULT 0,
    reservedQuantity INTEGER DEFAULT 0,
    lastRestocked TIMESTAMP,
    updatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users Table
CREATE TABLE agromart-users (
    userId VARCHAR(36) PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    address JSON,
    userType VARCHAR(20) DEFAULT 'customer',
    createdAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updatedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Order Items Table (for better normalization)
CREATE TABLE agromart-order-items (
    orderItemId VARCHAR(36) PRIMARY KEY,
    orderId VARCHAR(36) NOT NULL,
    productId VARCHAR(36) NOT NULL,
    quantity INTEGER NOT NULL,
    pricePerUnit DECIMAL(10,2) NOT NULL,
    totalPrice DECIMAL(10,2) NOT NULL
);
