import boto3

# Connect to CloudFormation to fetch the dynamically generated table name
cf_client = boto3.client('cloudformation', region_name='us-east-1')

try:
    print("Fetching dynamic table name from AWS CloudFormation...")
    response = cf_client.describe_stack_resource(
        StackName='flash-sale-engine',
        LogicalResourceId='FlashSaleTable'
    )
    TABLE_NAME = response['StackResourceDetail']['PhysicalResourceId']
    print(f"Found active table: {TABLE_NAME}")
except Exception as e:
    print(f"Error finding stack resource: {e}")
    TABLE_NAME = 'FlashSaleTable' # Fallback

# Initialize the DynamoDB client
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table(TABLE_NAME)

def seed_inventory():
    print("Seeding initial flash-sale inventory data...")
    table.put_item(
        Item={
            'PK': 'ITEM#101',
            'ItemName': 'Limited Edition Sneakers',
            'Stock': 50
        }
    )
    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_inventory()