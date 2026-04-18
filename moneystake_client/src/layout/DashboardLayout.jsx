import { useState, useEffect } from 'react'
import { Outlet, useNavigate, Link, useLocation } from 'react-router-dom'
import { 
  LayoutDashboard, ArrowLeftRight, Wallet, 
  TrendingUp, Shield, Settings, 
  ChevronDown, LogOut,
  FileText, DollarSign, Building,
  Lock, Key, Book, KeyRound, QrCode, CreditCard, User,
  ChevronLeft, ChevronRight
} from 'lucide-react'
import { Button } from '@/components/ui/button'
import { toast } from 'sonner'
import clientAPI from '@/api/client_api'
import SessionExpiryWarning from '@/components/SessionExpiryWarning'
import PinNotification from '@/components/PinNotification'

const menuItems = [
  { 
    title: 'Dashboard', 
    icon: LayoutDashboard, 
    path: '/' 
  },
  {
    title: 'Transactions',
    icon: ArrowLeftRight,
    submenu: [
      { title: 'Payin Report', icon: FileText, path: '/transactions/payin-report' },
      { title: 'Payout Report', icon: FileText, path: '/transactions/payout-report' },
    ]
  },
  {
    title: 'Wallet',
    icon: Wallet,
    submenu: [
      { title: 'Wallet Overview', icon: Wallet, path: '/wallet/overview' },
      { title: 'Wallet Statement', icon: FileText, path: '/wallet/statement' },
    ]
  },
  {
    title: 'Fund Manager',
    icon: TrendingUp,
    submenu: [
      { title: 'Fund Request', icon: FileText, path: '/fund-manager/request' },
      { title: 'Settle Fund', icon: DollarSign, path: '/fund-manager/settle' },
    ]
  },
  {
    title: 'Security',
    icon: Shield,
    submenu: [
      { title: 'Change Password', icon: Lock, path: '/security/change-password' },
      { title: 'Change PIN', icon: Key, path: '/security/change-pin' },
    ]
  },
  {
    title: 'Developer Zone',
    icon: Book,
    submenu: [
      { title: 'Documentation', icon: FileText, path: '/developer/documentation' },
      { title: 'Credentials', icon: KeyRound, path: '/developer/credentials' },
    ]
  },
  {
    title: 'Settings',
    icon: Settings,
    submenu: [
      { title: 'Add/Update Bank', icon: Building, path: '/settings/bank' },
    ]
  },
  { 
    title: 'Generate QR', 
    icon: QrCode, 
    path: '/generate-qr' 
  },
  { 
    title: 'My Commercials', 
    icon: CreditCard, 
    path: '/my-commercials' 
  },
]

export default function DashboardLayout() {
  const navigate = useNavigate()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [expandedMenus, setExpandedMenus] = useState({})
  const [merchantInfo, setMerchantInfo] = useState({
    name: 'Merchant User',
    email: 'merchant@example.com'
  })

  useEffect(() => {
    // Load merchant info from localStorage
    const merchantName = clientAPI.getMerchantName()
    const merchantId = clientAPI.getMerchantId()
    
    if (merchantName) {
      setMerchantInfo({
        name: merchantName,
        email: merchantId || 'merchant@example.com'
      })
    }

    // Verify token on mount
    verifyAuth()
  }, [])

  const verifyAuth = async () => {
    try {
      await clientAPI.verifyToken()
    } catch (error) {
      console.error('Token verification failed:', error)
      handleLogout()
    }
  }

  const handleLogout = () => {
    clientAPI.logout()
    toast.success('Logged out successfully')
    navigate('/login', { replace: true })
  }

  const toggleMenu = (title) => {
    setExpandedMenus(prev => ({ ...prev, [title]: !prev[title] }))
  }

  const isActive = (path) => location.pathname === path

  return (
    <div className="flex h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-purple-50">
      <SessionExpiryWarning />
      
      {/* Sidebar */}
      <aside className={`${sidebarOpen ? 'w-72' : 'w-20'} bg-gradient-to-b from-slate-900 via-slate-800 to-slate-900 border-r border-slate-700 shadow-2xl transition-all duration-300 flex flex-col`} style={{ fontFamily: 'Poppins, Inter, system-ui, sans-serif' }}>
        {sidebarOpen ? (
          <>
            {/* Logo Section - Open */}
            <div className="p-5 border-b border-slate-700/50 flex items-center justify-between bg-gradient-to-r from-emerald-900/30 to-teal-900/30">
              <div className="flex items-center gap-3">
                <img src="/moneystake.png" alt="MoneyStake" className="h-12 w-auto drop-shadow-lg" />
              </div>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="text-slate-400 hover:text-white hover:bg-white/10 transition-all rounded-lg"
                title="Close sidebar"
              >
                <ChevronLeft size={20} />
              </Button>
            </div>
          </>
        ) : (
          <>
            {/* Logo Section - Closed */}
            <div className="p-4 border-b border-slate-700/50 flex flex-col items-center gap-3 bg-gradient-to-r from-emerald-900/30 to-teal-900/30">
              <div className="relative">
                <div className="absolute inset-0 bg-gradient-to-br from-emerald-500 to-teal-600 blur-lg opacity-50 rounded-full"></div>
                <img src="/icon.png" alt="MoneyStake" className="h-10 w-10 relative z-10 drop-shadow-lg" />
              </div>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setSidebarOpen(!sidebarOpen)}
                className="text-slate-400 hover:text-white hover:bg-white/10 transition-all p-2 rounded-lg"
                title="Open sidebar"
              >
                <ChevronRight size={20} />
              </Button>
            </div>
          </>
        )}

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-3 space-y-1.5 scrollbar-thin scrollbar-thumb-slate-700 scrollbar-track-slate-800">
          {menuItems.map((item) => (
            <div key={item.title} className="animate-slide-in">
              {item.submenu ? (
                <div>
                  <button
                    onClick={() => toggleMenu(item.title)}
                    className={`w-full flex items-center ${sidebarOpen ? 'justify-between' : 'justify-center'} p-3 rounded-lg transition-all duration-200 hover:bg-white/5 text-slate-300 hover:text-white group relative overflow-hidden`}
                    title={!sidebarOpen ? item.title : ''}
                  >
                    <div className={`flex items-center gap-3 relative z-10 ${!sidebarOpen && 'justify-center'}`}>
                      <item.icon size={20} className="text-slate-400 group-hover:text-emerald-400 transition-colors" />
                      {sidebarOpen && <span className="font-medium text-sm tracking-wide">{item.title}</span>}
                    </div>
                    {sidebarOpen && (
                      <ChevronDown
                        size={16}
                        className={`transition-transform duration-300 relative z-10 text-slate-400 ${expandedMenus[item.title] ? 'rotate-180' : ''}`}
                      />
                    )}
                  </button>
                  {expandedMenus[item.title] && sidebarOpen && (
                    <div className="ml-8 mt-1 space-y-0.5 animate-slide-in border-l-2 border-slate-700 pl-3">
                      {item.submenu.map((subItem) => (
                        <Link
                          key={subItem.path}
                          to={subItem.path}
                          className={`flex items-center gap-3 p-2.5 rounded-lg transition-all duration-200 group ${
                            isActive(subItem.path) 
                              ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg shadow-emerald-500/30' 
                              : 'text-slate-400 hover:bg-white/5 hover:text-white'
                          }`}
                        >
                          <subItem.icon size={16} className="group-hover:scale-110 transition-transform duration-200" />
                          <span className="text-sm font-medium">{subItem.title}</span>
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <Link
                  to={item.path}
                  className={`flex items-center gap-3 p-3 rounded-lg transition-all duration-200 group ${
                    isActive(item.path) 
                      ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-lg shadow-emerald-500/30' 
                      : 'text-slate-300 hover:bg-white/5 hover:text-white'
                  } ${!sidebarOpen && 'justify-center'}`}
                  title={!sidebarOpen ? item.title : ''}
                >
                  <item.icon size={20} className={`transition-colors ${
                    isActive(item.path) 
                      ? 'text-white' 
                      : 'text-slate-400 group-hover:text-emerald-400'
                  }`} />
                  {sidebarOpen && <span className="font-medium text-sm tracking-wide">{item.title}</span>}
                </Link>
              )}
            </div>
          ))}
        </nav>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Top Navigation Bar */}
        <header className="bg-white border-b border-gray-200 shadow-md" style={{ fontFamily: 'Poppins, Inter, system-ui, sans-serif' }}>
          <div className="flex items-center justify-between px-6 py-3.5">
            {/* Portal Title */}
            <div className="flex-1">
              <h1 className="text-xl font-bold text-gray-800 tracking-tight">Merchant Portal</h1>
            </div>

            {/* Right Side Actions */}
            <div className="flex items-center gap-4">
              {/* User Profile */}
              <div className="flex items-center gap-3">
                <div className="text-right">
                  <p className="text-sm font-semibold text-gray-800 tracking-wide">{merchantInfo.name}</p>
                  <p className="text-xs text-gray-600 font-medium">{merchantInfo.email}</p>
                </div>
                <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-lg flex items-center justify-center text-white font-semibold shadow-md">
                  <User size={20} />
                </div>
              </div>

              {/* Logout Button */}
              <Button
                onClick={handleLogout}
                variant="ghost"
                className="flex items-center gap-2 text-gray-700 hover:bg-red-50 hover:text-red-600 rounded-lg transition-all duration-200 px-4 py-2.5 border border-gray-200 font-medium"
              >
                <LogOut size={18} />
                <span className="text-sm tracking-wide">Logout</span>
              </Button>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <div className="flex-1 overflow-y-auto scrollbar-thin scrollbar-thumb-slate-300 scrollbar-track-transparent" style={{ fontFamily: 'Poppins, Inter, system-ui, sans-serif' }}>
          {/* PIN Notification */}
          <PinNotification />
          
          <div className="p-6 animate-slide-in">
            <Outlet />
          </div>
        </div>
      </main>
    </div>
  )
}
