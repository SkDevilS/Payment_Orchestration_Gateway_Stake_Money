import { useState, useEffect } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Lock, User, RefreshCw } from 'lucide-react'
import { toast } from 'sonner'
import clientAPI from '@/api/client_api'
import { usePageTitle } from '@/hooks/usePageTitle'

export default function Login() {
  usePageTitle('Merchant Login');
  const navigate = useNavigate()
  const location = useLocation()
  const [credentials, setCredentials] = useState({ 
    merchantId: '', 
    password: ''
  })
  const [loading, setLoading] = useState(false)

  // Get the redirect path from location state or default to '/'
  const from = location.state?.from?.pathname || '/'

  useEffect(() => {
    // If already authenticated, redirect to dashboard
    if (clientAPI.isAuthenticated()) {
      navigate(from, { replace: true })
    }
  }, [navigate, from])

  const handleLogin = async (e) => {
    e.preventDefault()
    
    if (!credentials.merchantId || !credentials.password) {
      toast.error('Please fill all fields')
      return
    }

    setLoading(true)
    try {
      const response = await clientAPI.login(
        credentials.merchantId, 
        credentials.password
      )
      
      if (response.success) {
        toast.success(`Welcome back, ${response.merchantName}!`)
        // Redirect to the page they tried to visit or dashboard
        navigate(from, { replace: true })
      }
    } catch (error) {
      toast.error(error.message || 'Login failed. Please check your credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 via-violet-50 to-indigo-50 flex items-center justify-center p-4">
      {/* Main Container */}
      <div className="w-full max-w-6xl">
        <div className="bg-white rounded-2xl shadow-xl overflow-hidden">
          <div className="grid lg:grid-cols-2">
            {/* Left Side - Branding */}
            <div className="hidden lg:flex bg-gradient-to-r from-purple-900 via-purple-600 to-emerald-500 p-10 relative overflow-hidden">
              {/* Decorative Elements */}
              <div className="absolute inset-0 overflow-hidden">
                {/* Animated Gradient Orbs */}
                <div className="absolute top-0 right-0 w-96 h-96 bg-gradient-to-br from-emerald-400/20 to-transparent rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute bottom-0 left-0 w-80 h-80 bg-gradient-to-tr from-green-500/20 to-transparent rounded-full blur-3xl"></div>
                <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-72 h-72 bg-gradient-to-br from-teal-500/10 to-transparent rounded-full blur-2xl"></div>
                
                {/* Geometric Patterns */}
                <div className="absolute inset-0 opacity-20">
                  <div className="absolute top-20 left-10 w-20 h-20 border-2 border-white/30 rounded-lg rotate-12"></div>
                  <div className="absolute top-40 right-16 w-16 h-16 border-2 border-white/20 rounded-full"></div>
                  <div className="absolute bottom-32 left-20 w-24 h-24 border-2 border-white/25 rounded-lg -rotate-6"></div>
                  <div className="absolute bottom-20 right-32 w-12 h-12 bg-white/10 rounded-full"></div>
                </div>
              </div>

              <div className="relative z-10 flex flex-col justify-center items-center w-full text-center">
                {/* Logo with glow effect */}
                <div className="mb-8">
                  <div className="inline-block relative">
                    <div className="absolute inset-0 bg-white/20 blur-xl rounded-full"></div>
                    <img src="/moneystake.png" alt="MoneyStake" className="h-20 relative z-10 drop-shadow-2xl" />
                  </div>
                </div>

                {/* Heading with subtitle */}
                <div className="mb-10">
                  <h1 className="text-3xl font-extrabold text-white mb-2 drop-shadow-lg tracking-tight" style={{ fontFamily: 'Inter, system-ui, -apple-system, sans-serif' }}>
                    Merchant Portal
                  </h1>
                  <p className="text-white/90 text-base font-medium">Grow your business with seamless payments</p>
                </div>

                {/* Features Grid - 2x2 with enhanced styling */}
                <div className="grid grid-cols-2 gap-4 max-w-md mx-auto">
                  {/* Feature 1 */}
                  <div className="bg-white/15 backdrop-blur-md rounded-2xl p-6 hover:bg-white/20 hover:scale-105 transition-all duration-300 border border-white/20 shadow-xl text-center">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-white/30 to-white/10 flex items-center justify-center mb-4 shadow-lg mx-auto">
                      <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                      </svg>
                    </div>
                    <h3 className="text-white font-bold mb-1 text-lg">Instant</h3>
                    <p className="text-white/90 text-sm">Fast settlements</p>
                  </div>

                  {/* Feature 2 */}
                  <div className="bg-white/15 backdrop-blur-md rounded-2xl p-6 hover:bg-white/20 hover:scale-105 transition-all duration-300 border border-white/20 shadow-xl text-center">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-white/30 to-white/10 flex items-center justify-center mb-4 shadow-lg mx-auto">
                      <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                      </svg>
                    </div>
                    <h3 className="text-white font-bold mb-1 text-lg">Reports</h3>
                    <p className="text-white/90 text-sm">Real-time tracking</p>
                  </div>

                  {/* Feature 3 */}
                  <div className="bg-white/15 backdrop-blur-md rounded-2xl p-6 hover:bg-white/20 hover:scale-105 transition-all duration-300 border border-white/20 shadow-xl text-center">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-white/30 to-white/10 flex items-center justify-center mb-4 shadow-lg mx-auto">
                      <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" />
                      </svg>
                    </div>
                    <h3 className="text-white font-bold mb-1 text-lg">Secure</h3>
                    <p className="text-white/90 text-sm">Protected payments</p>
                  </div>

                  {/* Feature 4 */}
                  <div className="bg-white/15 backdrop-blur-md rounded-2xl p-6 hover:bg-white/20 hover:scale-105 transition-all duration-300 border border-white/20 shadow-xl text-center">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-white/30 to-white/10 flex items-center justify-center mb-4 shadow-lg mx-auto">
                      <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 5.636l-3.536 3.536m0 5.656l3.536 3.536M9.172 9.172L5.636 5.636m3.536 9.192l-3.536 3.536M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-5 0a4 4 0 11-8 0 4 4 0 018 0z" />
                      </svg>
                    </div>
                    <h3 className="text-white font-bold mb-1 text-lg">Support</h3>
                    <p className="text-white/90 text-sm">24/7 assistance</p>
                  </div>
                </div>
              </div>
            </div>

            {/* Right Side - Login Form */}
            <div className="p-8 lg:p-12 flex flex-col justify-center bg-white" style={{ fontFamily: 'Inter, system-ui, -apple-system, sans-serif' }}>
              {/* Mobile Logo */}
              <div className="lg:hidden mb-8 text-center">
                <img src="/moneystake.png" alt="MoneyStake" className="h-10 mx-auto" />
              </div>

              <div className="mb-8">
                <h2 className="text-3xl font-bold text-slate-900 mb-2 tracking-tight">Merchant Login</h2>
                <p className="text-slate-600 font-medium">Access your merchant dashboard</p>
              </div>

              <form onSubmit={handleLogin} className="space-y-5">
                {/* Merchant ID */}
                <div className="space-y-2">
                  <Label htmlFor="merchantId" className="text-sm font-medium text-slate-700">
                    Merchant ID
                  </Label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none">
                      <User className="h-5 w-5 text-slate-400" />
                    </div>
                    <Input
                      id="merchantId"
                      type="text"
                      placeholder="Enter your merchant ID"
                      value={credentials.merchantId}
                      onChange={(e) => setCredentials({ ...credentials, merchantId: e.target.value })}
                      className="pl-10 h-12 border-slate-300 focus:border-emerald-600 focus:ring-emerald-600"
                      required
                      disabled={loading}
                    />
                  </div>
                </div>

                {/* Password */}
                <div className="space-y-2">
                  <Label htmlFor="password" className="text-sm font-medium text-slate-700">
                    Password
                  </Label>
                  <div className="relative">
                    <div className="absolute inset-y-0 left-0 flex items-center pl-3 pointer-events-none">
                      <Lock className="h-5 w-5 text-slate-400" />
                    </div>
                    <Input
                      id="password"
                      type="password"
                      placeholder="Enter your password"
                      value={credentials.password}
                      onChange={(e) => setCredentials({ ...credentials, password: e.target.value })}
                      className="pl-10 h-12 border-slate-300 focus:border-emerald-600 focus:ring-emerald-600"
                      required
                      disabled={loading}
                    />
                  </div>
                </div>

                {/* Remember Me */}
                <div className="flex items-center justify-between">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input 
                      type="checkbox" 
                      className="w-4 h-4 rounded border-slate-300 text-emerald-600 focus:ring-emerald-600"
                      disabled={loading}
                    />
                    <span className="text-sm text-slate-600">Remember me</span>
                  </label>
                  <a href="#" className="text-sm text-emerald-600 hover:text-emerald-700 font-medium">
                    Forgot password?
                  </a>
                </div>

                {/* Submit Button */}
                <Button 
                  type="submit" 
                  disabled={loading}
                  className="w-full h-12 bg-gradient-to-r from-purple-600 to-emerald-600 hover:from-purple-700 hover:to-emerald-700 text-white font-medium shadow-lg hover:shadow-xl transition-all"
                >
                  {loading ? (
                    <span className="flex items-center justify-center gap-2">
                      <RefreshCw className="h-5 w-5 animate-spin" />
                      Signing in...
                    </span>
                  ) : (
                    'Sign In'
                  )}
                </Button>
              </form>

              {/* Support Link */}
              <div className="mt-6 text-center">
                <p className="text-sm text-slate-600">
                  Need assistance?{' '}
                  <a href="#" className="text-emerald-600 hover:text-emerald-700 font-medium">
                    Contact Support
                  </a>
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
