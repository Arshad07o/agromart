"use client"

import { useState, useEffect } from "react"
import { ShoppingCart, Search, User, Menu, Star, Truck, Shield, Phone } from 'lucide-react'
import Image from "next/image"
import Link from "next/link"

import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"

interface Product {
  id: string
  name: string
  price: number
  category: string
  image: string
  rating: number
  inStock: boolean
  farmer: string
  location: string
  description: string
}

export default function AgroMart() {
  const [products, setProducts] = useState<Product[]>([])
  const [searchTerm, setSearchTerm] = useState("")
  const [selectedCategory, setSelectedCategory] = useState("all")
  const [cart, setCart] = useState<Product[]>([])

  // Mock products data - in real app, this would come from your Lambda API
  const mockProducts: Product[] = [
    {
      id: "1",
      name: "Organic Tomatoes",
      price: 45,
      category: "vegetables",
      image: "/fresh-organic-tomatoes.png",
      rating: 4.5,
      inStock: true,
      farmer: "Rajesh Kumar",
      location: "Punjab",
      description: "Fresh organic tomatoes grown without pesticides"
    },
    {
      id: "2",
      name: "Basmati Rice",
      price: 120,
      category: "grains",
      image: "/basmati-rice-grains.png",
      rating: 4.8,
      inStock: true,
      farmer: "Sunita Devi",
      location: "Haryana",
      description: "Premium quality basmati rice, aged for 2 years"
    },
    {
      id: "3",
      name: "Fresh Mangoes",
      price: 80,
      category: "fruits",
      image: "/fresh-mangoes.png",
      rating: 4.7,
      inStock: true,
      farmer: "Mohan Singh",
      location: "Maharashtra",
      description: "Sweet and juicy Alphonso mangoes"
    },
    {
      id: "4",
      name: "Organic Wheat",
      price: 35,
      category: "grains",
      image: "/organic-wheat-grains.png",
      rating: 4.3,
      inStock: true,
      farmer: "Priya Sharma",
      location: "Uttar Pradesh",
      description: "Organically grown wheat flour, stone ground"
    },
    {
      id: "5",
      name: "Fresh Spinach",
      price: 25,
      category: "vegetables",
      image: "/fresh-green-spinach.png",
      rating: 4.2,
      inStock: true,
      farmer: "Amit Patel",
      location: "Gujarat",
      description: "Fresh green spinach leaves, rich in iron"
    },
    {
      id: "6",
      name: "Coconut Oil",
      price: 150,
      category: "oils",
      image: "/coconut-oil-bottle.png",
      rating: 4.6,
      inStock: true,
      farmer: "Lakshmi Nair",
      location: "Kerala",
      description: "Pure cold-pressed coconut oil"
    }
  ]

  useEffect(() => {
    setProducts(mockProducts)
  }, [])

  const filteredProducts = products.filter(product => {
    const matchesSearch = product.name.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCategory = selectedCategory === "all" || product.category === selectedCategory
    return matchesSearch && matchesCategory
  })

  const addToCart = (product: Product) => {
    setCart([...cart, product])
  }

  const categories = [
    { value: "all", label: "All Products" },
    { value: "vegetables", label: "Vegetables" },
    { value: "fruits", label: "Fruits" },
    { value: "grains", label: "Grains" },
    { value: "oils", label: "Oils" }
  ]

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b bg-white sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <h1 className="text-2xl font-bold text-green-600">AgroMart</h1>
              <p className="text-sm text-muted-foreground hidden md:block">Farm Fresh to Your Door</p>
            </div>
            
            <div className="flex-1 max-w-md mx-4">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-muted-foreground h-4 w-4" />
                <Input
                  placeholder="Search for fresh produce..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <Button variant="ghost" size="icon" className="relative">
                <ShoppingCart className="h-5 w-5" />
                {cart.length > 0 && (
                  <Badge className="absolute -top-2 -right-2 h-5 w-5 rounded-full p-0 flex items-center justify-center text-xs">
                    {cart.length}
                  </Badge>
                )}
              </Button>
              <Button variant="ghost" size="icon">
                <User className="h-5 w-5" />
              </Button>
              <Button variant="ghost" size="icon" className="md:hidden">
                <Menu className="h-5 w-5" />
              </Button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="bg-gradient-to-r from-green-50 to-green-100 py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-2 gap-8 items-center">
            <div>
              <h2 className="text-4xl font-bold text-gray-900 mb-4">
                Fresh from Farm to Your Table
              </h2>
              <p className="text-lg text-gray-600 mb-6">
                Connect directly with local farmers and get the freshest produce delivered to your doorstep. 
                Support sustainable farming and enjoy chemical-free, organic products.
              </p>
              <div className="flex space-x-4">
                <Button size="lg" className="bg-green-600 hover:bg-green-700">
                  Shop Now
                </Button>
                <Button variant="outline" size="lg">
                  Learn More
                </Button>
              </div>
            </div>
            <div className="relative">
              <Image
                src="/farmers-market-vegetables.png"
                alt="Fresh produce from local farmers"
                width={600}
                height={400}
                className="rounded-lg shadow-lg"
              />
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-12 bg-white">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="bg-green-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <Truck className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Free Delivery</h3>
              <p className="text-gray-600">Free delivery on orders above ₹500</p>
            </div>
            <div className="text-center">
              <div className="bg-green-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <Shield className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold mb-2">Quality Assured</h3>
              <p className="text-gray-600">100% organic and pesticide-free products</p>
            </div>
            <div className="text-center">
              <div className="bg-green-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                <Phone className="h-8 w-8 text-green-600" />
              </div>
              <h3 className="text-xl font-semibold mb-2">24/7 Support</h3>
              <p className="text-gray-600">Round the clock customer support</p>
            </div>
          </div>
        </div>
      </section>

      {/* Category Filter */}
      <section className="py-8 bg-gray-50">
        <div className="container mx-auto px-4">
          <div className="flex flex-wrap gap-4 justify-center">
            {categories.map((category) => (
              <Button
                key={category.value}
                variant={selectedCategory === category.value ? "default" : "outline"}
                onClick={() => setSelectedCategory(category.value)}
                className={selectedCategory === category.value ? "bg-green-600 hover:bg-green-700" : ""}
              >
                {category.label}
              </Button>
            ))}
          </div>
        </div>
      </section>

      {/* Products Grid */}
      <section className="py-12">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-8">Fresh Products</h2>
          <div className="grid sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {filteredProducts.map((product) => (
              <Card key={product.id} className="overflow-hidden hover:shadow-lg transition-shadow">
                <CardHeader className="p-0">
                  <div className="relative">
                    <Image
                      src={product.image || "/placeholder.svg"}
                      alt={product.name}
                      width={200}
                      height={200}
                      className="w-full h-48 object-cover"
                    />
                    {!product.inStock && (
                      <Badge className="absolute top-2 right-2 bg-red-500">Out of Stock</Badge>
                    )}
                  </div>
                </CardHeader>
                <CardContent className="p-4">
                  <CardTitle className="text-lg mb-2">{product.name}</CardTitle>
                  <p className="text-sm text-gray-600 mb-2">{product.description}</p>
                  <div className="flex items-center mb-2">
                    <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                    <span className="text-sm ml-1">{product.rating}</span>
                  </div>
                  <p className="text-sm text-gray-500 mb-2">
                    By {product.farmer} • {product.location}
                  </p>
                  <div className="flex items-center justify-between">
                    <span className="text-xl font-bold text-green-600">₹{product.price}/kg</span>
                  </div>
                </CardContent>
                <CardFooter className="p-4 pt-0">
                  <Button 
                    className="w-full bg-green-600 hover:bg-green-700"
                    onClick={() => addToCart(product)}
                    disabled={!product.inStock}
                  >
                    {product.inStock ? "Add to Cart" : "Out of Stock"}
                  </Button>
                </CardFooter>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <h3 className="text-xl font-bold mb-4 text-green-400">AgroMart</h3>
              <p className="text-gray-300">
                Connecting farmers directly with consumers for fresh, organic produce.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Quick Links</h4>
              <ul className="space-y-2 text-gray-300">
                <li><Link href="#" className="hover:text-green-400">About Us</Link></li>
                <li><Link href="#" className="hover:text-green-400">Products</Link></li>
                <li><Link href="#" className="hover:text-green-400">Farmers</Link></li>
                <li><Link href="#" className="hover:text-green-400">Contact</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Categories</h4>
              <ul className="space-y-2 text-gray-300">
                <li><Link href="#" className="hover:text-green-400">Vegetables</Link></li>
                <li><Link href="#" className="hover:text-green-400">Fruits</Link></li>
                <li><Link href="#" className="hover:text-green-400">Grains</Link></li>
                <li><Link href="#" className="hover:text-green-400">Oils</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Support</h4>
              <ul className="space-y-2 text-gray-300">
                <li><Link href="#" className="hover:text-green-400">Help Center</Link></li>
                <li><Link href="#" className="hover:text-green-400">Shipping Info</Link></li>
                <li><Link href="#" className="hover:text-green-400">Returns</Link></li>
                <li><Link href="#" className="hover:text-green-400">Track Order</Link></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-700 mt-8 pt-8 text-center text-gray-300">
            <p>&copy; 2024 AgroMart. All rights reserved. Supporting farmers, serving fresh.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
