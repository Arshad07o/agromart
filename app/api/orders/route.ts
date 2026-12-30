export async function POST(request: Request) {
  const body = await request.json()
  
  // This would trigger your order processing Lambda workflow
  const response = await fetch(`${process.env.LAMBDA_API_URL}/orders`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  })
  
  const result = await response.json()
  return Response.json(result)
}

export async function GET(request: Request) {
  const { searchParams } = new URL(request.url)
  const userId = searchParams.get('userId')
  
  // This would call your Lambda function to get user orders
  const response = await fetch(`${process.env.LAMBDA_API_URL}/orders?userId=${userId}`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  })
  
  const orders = await response.json()
  return Response.json(orders)
}
