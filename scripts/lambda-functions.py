import json
import boto3
import uuid
from datetime import datetime
from decimal import Decimal

# Initialize AWS services
dynamodb = boto3.resource('dynamodb')
s3 = boto3.client('s3')
eventbridge = boto3.client('events')

# Environment variables - you'll set these in Lambda
# S3_BUCKET_ARN = "arn:aws:s3:::your-agromart-bucket"
# PRODUCTS_TABLE = "agromart-products"
# ORDERS_TABLE = "agromart-orders"
# INVENTORY_TABLE = "agromart-inventory"
# USERS_TABLE = "agromart-users"

def lambda_handler(event, context):
    """
    Main Lambda handler for AgroMart API
    Routes requests based on HTTP method and path
    """
    
    http_method = event.get('httpMethod', '')
    path = event.get('path', '')
    
    try:
        if path == '/products':
            if http_method == 'GET':
                return get_products(event)
            elif http_method == 'POST':
                return create_product(event)
        
        elif path == '/orders':
            if http_method == 'POST':
                return create_order(event)
            elif http_method == 'GET':
                return get_orders(event)
        
        elif path == '/inventory':
            if http_method == 'GET':
                return get_inventory(event)
            elif http_method == 'PUT':
                return update_inventory(event)
        
        elif path == '/users':
            if http_method == 'POST':
                return create_user(event)
            elif http_method == 'GET':
                return get_user(event)
        
        else:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'Endpoint not found'})
            }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': str(e)})
        }

def get_products(event):
    """Get all products or filter by category"""
    
    table = dynamodb.Table('agromart-products')  # Replace with your DynamoDB table name
    
    query_params = event.get('queryStringParameters') or {}
    category = query_params.get('category')
    
    try:
        if category:
            response = table.scan(
                FilterExpression='category = :category',
                ExpressionAttributeValues={':category': category}
            )
        else:
            response = table.scan()
        
        products = response.get('Items', [])
        
        # Convert Decimal to float for JSON serialization
        for product in products:
            if 'price' in product:
                product['price'] = float(product['price'])
            if 'rating' in product:
                product['rating'] = float(product['rating'])
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(products)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to get products: {str(e)}'})
        }

def create_product(event):
    """Create a new product"""
    
    table = dynamodb.Table('agromart-products')  # Replace with your DynamoDB table name
    
    try:
        body = json.loads(event['body'])
        
        product_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        product = {
            'id': product_id,
            'name': body['name'],
            'price': Decimal(str(body['price'])),
            'category': body['category'],
            'description': body.get('description', ''),
            'farmer': body['farmer'],
            'location': body['location'],
            'inStock': body.get('inStock', True),
            'rating': Decimal(str(body.get('rating', 0))),
            'createdAt': timestamp,
            'updatedAt': timestamp
        }
        
        table.put_item(Item=product)
        
        # Trigger inventory creation event
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'agromart.products',
                    'DetailType': 'Product Created',
                    'Detail': json.dumps({
                        'productId': product_id,
                        'name': body['name'],
                        'farmer': body['farmer']
                    })
                }
            ]
        )
        
        return {
            'statusCode': 201,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'Product created successfully', 'productId': product_id})
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to create product: {str(e)}'})
        }

def create_order(event):
    """Create a new order and trigger workflow"""
    
    orders_table = dynamodb.Table('agromart-orders')  # Replace with your DynamoDB table name
    
    try:
        body = json.loads(event['body'])
        
        order_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        order = {
            'orderId': order_id,
            'userId': body['userId'],
            'items': body['items'],
            'totalAmount': Decimal(str(body['totalAmount'])),
            'status': 'pending',
            'shippingAddress': body['shippingAddress'],
            'paymentMethod': body.get('paymentMethod', 'cod'),
            'createdAt': timestamp,
            'updatedAt': timestamp
        }
        
        orders_table.put_item(Item=order)
        
        # Trigger order processing workflow
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'agromart.orders',
                    'DetailType': 'Order Created',
                    'Detail': json.dumps({
                        'orderId': order_id,
                        'userId': body['userId'],
                        'items': body['items'],
                        'totalAmount': float(body['totalAmount'])
                    })
                }
            ]
        )
        
        return {
            'statusCode': 201,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'Order created successfully', 'orderId': order_id})
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to create order: {str(e)}'})
        }

def get_orders(event):
    """Get orders for a user"""
    
    table = dynamodb.Table('agromart-orders')  # Replace with your DynamoDB table name
    
    query_params = event.get('queryStringParameters') or {}
    user_id = query_params.get('userId')
    
    if not user_id:
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'userId is required'})
        }
    
    try:
        response = table.scan(
            FilterExpression='userId = :userId',
            ExpressionAttributeValues={':userId': user_id}
        )
        
        orders = response.get('Items', [])
        
        # Convert Decimal to float for JSON serialization
        for order in orders:
            if 'totalAmount' in order:
                order['totalAmount'] = float(order['totalAmount'])
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(orders)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to get orders: {str(e)}'})
        }

def get_inventory(event):
    """Get inventory information"""
    
    table = dynamodb.Table('agromart-inventory')  # Replace with your DynamoDB table name
    
    try:
        response = table.scan()
        inventory = response.get('Items', [])
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(inventory)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to get inventory: {str(e)}'})
        }

def update_inventory(event):
    """Update inventory levels"""
    
    table = dynamodb.Table('agromart-inventory')  # Replace with your DynamoDB table name
    
    try:
        body = json.loads(event['body'])
        product_id = body['productId']
        quantity_change = body['quantityChange']
        
        response = table.update_item(
            Key={'productId': product_id},
            UpdateExpression='ADD quantity :change SET updatedAt = :timestamp',
            ExpressionAttributeValues={
                ':change': quantity_change,
                ':timestamp': datetime.utcnow().isoformat()
            },
            ReturnValues='UPDATED_NEW'
        )
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'Inventory updated successfully'})
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to update inventory: {str(e)}'})
        }

def create_user(event):
    """Create a new user"""
    
    table = dynamodb.Table('agromart-users')  # Replace with your DynamoDB table name
    
    try:
        body = json.loads(event['body'])
        
        user_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        user = {
            'userId': user_id,
            'email': body['email'],
            'name': body['name'],
            'phone': body.get('phone', ''),
            'address': body.get('address', {}),
            'userType': body.get('userType', 'customer'),  # customer or farmer
            'createdAt': timestamp,
            'updatedAt': timestamp
        }
        
        table.put_item(Item=user)
        
        return {
            'statusCode': 201,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'message': 'User created successfully', 'userId': user_id})
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to create user: {str(e)}'})
        }

def get_user(event):
    """Get user information"""
    
    table = dynamodb.Table('agromart-users')  # Replace with your DynamoDB table name
    
    query_params = event.get('queryStringParameters') or {}
    user_id = query_params.get('userId')
    
    if not user_id:
        return {
            'statusCode': 400,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': 'userId is required'})
        }
    
    try:
        response = table.get_item(Key={'userId': user_id})
        user = response.get('Item')
        
        if not user:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                },
                'body': json.dumps({'error': 'User not found'})
            }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(user)
        }
    
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({'error': f'Failed to get user: {str(e)}'})
        }

# Order Processing Workflow Lambda Functions

def order_validation_handler(event, context):
    """Lambda function to validate orders"""
    
    try:
        order_data = json.loads(event['Records'][0]['body'])
        order_id = order_data['orderId']
        
        # Validate order items, check inventory, etc.
        orders_table = dynamodb.Table('agromart-orders')
        
        # Update order status
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, updatedAt = :timestamp',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'validated',
                ':timestamp': datetime.utcnow().isoformat()
            }
        )
        
        # Trigger next step in workflow
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'agromart.workflow',
                    'DetailType': 'Order Validated',
                    'Detail': json.dumps(order_data)
                }
            ]
        )
        
        return {'statusCode': 200, 'body': json.dumps('Order validated successfully')}
    
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps(f'Error: {str(e)}')}

def payment_processing_handler(event, context):
    """Lambda function to process payments"""
    
    try:
        order_data = json.loads(event['Records'][0]['body'])
        order_id = order_data['orderId']
        
        # Process payment logic here
        # For demo, we'll just mark as paid
        
        orders_table = dynamodb.Table('agromart-orders')
        
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, paymentStatus = :payment_status, updatedAt = :timestamp',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'paid',
                ':payment_status': 'completed',
                ':timestamp': datetime.utcnow().isoformat()
            }
        )
        
        # Trigger inventory update
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'agromart.workflow',
                    'DetailType': 'Payment Processed',
                    'Detail': json.dumps(order_data)
                }
            ]
        )
        
        return {'statusCode': 200, 'body': json.dumps('Payment processed successfully')}
    
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps(f'Error: {str(e)}')}

def inventory_update_handler(event, context):
    """Lambda function to update inventory after order"""
    
    try:
        order_data = json.loads(event['Records'][0]['body'])
        
        inventory_table = dynamodb.Table('agromart-inventory')
        
        # Update inventory for each item in the order
        for item in order_data['items']:
            inventory_table.update_item(
                Key={'productId': item['productId']},
                UpdateExpression='ADD quantity :quantity_change SET updatedAt = :timestamp',
                ExpressionAttributeValues={
                    ':quantity_change': -item['quantity'],
                    ':timestamp': datetime.utcnow().isoformat()
                }
            )
        
        # Trigger notification
        eventbridge.put_events(
            Entries=[
                {
                    'Source': 'agromart.workflow',
                    'DetailType': 'Inventory Updated',
                    'Detail': json.dumps(order_data)
                }
            ]
        )
        
        return {'statusCode': 200, 'body': json.dumps('Inventory updated successfully')}
    
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps(f'Error: {str(e)}')}

def notification_handler(event, context):
    """Lambda function to send notifications"""
    
    try:
        order_data = json.loads(event['Records'][0]['body'])
        order_id = order_data['orderId']
        user_id = order_data['userId']
        
        # Send notification to user (email, SMS, etc.)
        # For demo, we'll just log the notification
        
        print(f"Sending notification to user {user_id} for order {order_id}")
        
        # Update order status to confirmed
        orders_table = dynamodb.Table('agromart-orders')
        
        orders_table.update_item(
            Key={'orderId': order_id},
            UpdateExpression='SET #status = :status, updatedAt = :timestamp',
            ExpressionAttributeNames={'#status': 'status'},
            ExpressionAttributeValues={
                ':status': 'confirmed',
                ':timestamp': datetime.utcnow().isoformat()
            }
        )
        
        return {'statusCode': 200, 'body': json.dumps('Notification sent successfully')}
    
    except Exception as e:
        return {'statusCode': 500, 'body': json.dumps(f'Error: {str(e)}')}
