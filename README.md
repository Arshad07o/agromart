# AgroMart

**Serverless Workflow Management for E-commerce System**

AgroMart is a farm-to-table e-commerce web application that connects local farmers directly with consumers. It pairs a **Next.js** storefront with an **AWS serverless** backend blueprint (Lambda, DynamoDB, EventBridge, and S3) for managing products, orders, inventory, and users.

## Features

- **Storefront UI** — Product catalog displaying organic produce with ratings, pricing (`₹/kg`), farmer name, and location.
- **Search & Filtering** — Search products by name and filter by category (`Vegetables`, `Fruits`, `Grains`, `Oils`).
- **Cart Counter** — Add products to the cart with a live item badge in the header.
- **API Proxy Routes** — Next.js App Router endpoints that forward product and order requests to AWS Lambda via API Gateway.
- **Event-Driven Order Workflow** — Python Lambda functions connected through Amazon EventBridge for order validation, payment processing, inventory updates, and notifications.

> **Note:** The frontend (`app/page.tsx`) currently uses mock product data out of the box so you can run and preview the UI locally without AWS credentials. The API routes and Python scripts are ready to wire up to a deployed AWS backend.

## Tech Stack

- **Frontend:** Next.js 15, React 19, TypeScript, Tailwind CSS v4, shadcn/ui (Radix UI), Lucide Icons
- **Backend (AWS):** Python (`boto3`), AWS Lambda, Amazon DynamoDB, Amazon EventBridge, Amazon S3

## Project Structure

```text
agromart-ecommerce/
├── app/
│   ├── api/
│   │   ├── orders/route.ts          # Proxies GET/POST orders to LAMBDA_API_URL
│   │   └── products/route.ts        # Proxies GET/POST products to LAMBDA_API_URL
│   ├── globals.css                  # Global styles
│   ├── layout.tsx                   # Root layout and fonts
│   └── page.tsx                     # Storefront UI (mock data, search, filters, cart)
├── components/
│   ├── theme-provider.tsx
│   └── ui/                          # Reusable shadcn/ui components
├── public/                          # Product and hero images
├── scripts/
│   ├── create-dynamodb-tables.sql   # Conceptual schemas for DynamoDB tables
│   └── lambda-functions.py          # Main API & order workflow Lambda handlers
├── aws-config.json                  # Reference config for AWS resources
├── next.config.mjs
├── package.json
└── tsconfig.json
```

## Getting Started

### Prerequisites

- **Node.js** 18 or higher
- **npm** or **pnpm**

### Installation & Local Run

1. Clone the repository:

   ```bash
   git clone https://github.com/Arshad07o/agromart.git
   cd agromart
   ```

2. Install dependencies:

   ```bash
   pnpm install
   ```

   *(or `npm install`)*

3. *(Optional)* Create a `.env.local` file in the project root to connect the Next.js API routes to your deployed API Gateway / Lambda endpoint:

   ```env
   LAMBDA_API_URL=https://your-api-id.execute-api.region.amazonaws.com/stage
   ```

4. Start the development server:

   ```bash
   pnpm dev
   ```

   *(or `npm run dev`)*

5. Open [http://localhost:3000](http://localhost:3000) in your browser.

### Available Scripts

| Command | Description |
| --- | --- |
| `npm run dev` / `pnpm dev` | Starts the development server |
| `npm run build` / `pnpm build` | Builds the app for production |
| `npm run start` / `pnpm start` | Runs the production build |
| `npm run lint` / `pnpm lint` | Runs ESLint checks |

## API Endpoints

The Next.js API routes in `app/api/` forward requests to `${LAMBDA_API_URL}`:

| Endpoint | Method | Description |
| --- | --- | --- |
| `/api/products` | `GET` | Fetch all products (Lambda also supports `?category=`) |
| `/api/products` | `POST` | Create a new product and emit a `Product Created` event |
| `/api/orders` | `GET` | Fetch orders for a user (`?userId=<id>`) |
| `/api/orders` | `POST` | Create an order and emit an `Order Created` event |

The Lambda handler in `scripts/lambda-functions.py` additionally supports:

- `GET /inventory` and `PUT /inventory` — Read and update stock quantities
- `POST /users` and `GET /users?userId=<id>` — Create and retrieve users (`customer` or `farmer`)

## AWS Backend Overview

### DynamoDB Tables

Defined in `aws-config.json` (with conceptual SQL schemas in `scripts/create-dynamodb-tables.sql`):

| Table Name | Partition Key | Type |
| --- | --- | --- |
| `agromart-products` | `id` | String (`S`) |
| `agromart-orders` | `orderId` | String (`S`) |
| `agromart-inventory` | `productId` | String (`S`) |
| `agromart-users` | `userId` | String (`S`) |

### Serverless Order Workflow

Events published to the `agromart-event-bus` EventBridge bus drive the order lifecycle across the Lambda handlers in `scripts/lambda-functions.py`:

```text
Order Created
  └── order_validation_handler     → status: "validated"
        └── payment_processing_handler → status: "paid", paymentStatus: "completed"
              └── inventory_update_handler → decrements stock in agromart-inventory
                    └── notification_handler   → logs notification, status: "confirmed"
```

### Deployment Notes

Before deploying the backend to AWS:

- Create the four DynamoDB tables listed above (using the AWS Console, CLI, or CloudFormation).
- Replace the placeholder S3 bucket name (`your-agromart-bucket`) in `aws-config.json` and Lambda environment variables.
- Review the Lambda runtime in `aws-config.json` (currently `python3.9`) and choose a currently supported Python runtime in your AWS region.
- Configure EventBridge rules (and SQS queues, as the workflow handlers read from `event['Records'][0]['body']`) to route events between the workflow functions.
- Set `LAMBDA_API_URL` in your frontend hosting environment.
