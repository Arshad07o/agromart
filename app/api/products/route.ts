export async function GET() {
  // This would call your Lambda function
  const response = await fetch(`${process.env.LAMBDA_API_URL}/products`, {
    method: 'GET',
    headers: {
      'Content-Type': 'application/json',
    },
  })
  
  const products = await response.json()
  return Response.json(products)
}

export async function POST(request: Request) {
  const body = await request.json()
  
  // This would call your Lambda function to create a new product
  const response = await fetch(`${process.env.LAMBDA_API_URL}/products`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  })
  
  const result = await response.json()
  return Response.json(result)
}
