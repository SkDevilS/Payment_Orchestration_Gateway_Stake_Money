import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { 
  KeyRound, Shield, Copy, 
  Eye, EyeOff, Lock, Loader2,
  ArrowRightLeft, FileKey, RefreshCw, Info
} from 'lucide-react'
import { toast } from 'sonner'
import clientAPI from '@/api/client_api'
import PinVerificationDialog from '@/components/PinVerificationDialog'

export default function Credentials() {
  const [loading, setLoading] = useState(true)
  const [credentials, setCredentials] = useState(null)
  const [showAuthKey, setShowAuthKey] = useState(false)
  const [showModuleSecret, setShowModuleSecret] = useState(false)
  const [showAesIv, setShowAesIv] = useState(false)
  const [showAesKey, setShowAesKey] = useState(false)
  const [encryptionMode, setEncryptionMode] = useState('encrypt')
  const [plainText, setPlainText] = useState('')
  const [encryptedText, setEncryptedText] = useState('')
  const [decryptedText, setDecryptedText] = useState('')
  const [processing, setProcessing] = useState(false)
  
  const [pinVerified, setPinVerified] = useState(false)
  const [showPinDialog, setShowPinDialog] = useState(false)
  const [pendingAction, setPendingAction] = useState(null)
  const [hasPinSet, setHasPinSet] = useState(true)

  useEffect(() => {
    loadCredentials()
    checkPinStatus()
    
    return () => {
      setPinVerified(false)
      setShowAuthKey(false)
      setShowModuleSecret(false)
      setShowAesIv(false)
      setShowAesKey(false)
    }
  }, [])

  const checkPinStatus = async () => {
    try {
      const response = await clientAPI.checkPinStatus()
      if (response.success) {
        setHasPinSet(response.hasPinSet)
      }
    } catch (error) {
      console.error('Error checking PIN status:', error)
    }
  }

  const loadCredentials = async () => {
    try {
      setLoading(true)
      const response = await clientAPI.getCredentials()
      if (response.success) {
        setCredentials(response.credentials)
      }
    } catch (error) {
      toast.error(error.message || 'Failed to load credentials')
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = (text, label) => {
    if (!text) return toast.error('No value to copy')
    navigator.clipboard.writeText(text)
    toast.success(`${label} copied!`)
  }

  const handleEncrypt = async () => {
    if (!plainText.trim()) return toast.error('Enter text to encrypt')
    try {
      setProcessing(true)
      const response = await clientAPI.encryptData(plainText)
      if (response.success) {
        setEncryptedText(response.encryptedText)
        toast.success('Encrypted!')
      }
    } catch (error) {
      toast.error(error.message)
    } finally {
      setProcessing(false)
    }
  }

  const handleDecrypt = async () => {
    if (!encryptedText.trim()) return toast.error('Enter encrypted text')
    try {
      setProcessing(true)
      const response = await clientAPI.decryptData(encryptedText)
      if (response.success) {
        setDecryptedText(response.decryptedText)
        toast.success('Decrypted!')
      }
    } catch (error) {
      toast.error(error.message)
    } finally {
      setProcessing(false)
    }
  }

  const handleToggleVisibility = (credentialType) => {
    if (!hasPinSet) {
      toast.error('Please set your transaction PIN first to view credentials', {
        duration: 4000,
        action: {
          label: 'Set PIN',
          onClick: () => window.location.href = '/security/change-pin'
        }
      })
      return
    }

    if (!pinVerified) {
      setPendingAction(credentialType)
      setShowPinDialog(true)
      return
    }

    switch (credentialType) {
      case 'authKey':
        setShowAuthKey(!showAuthKey)
        break
      case 'moduleSecret':
        setShowModuleSecret(!showModuleSecret)
        break
      case 'aesIv':
        setShowAesIv(!showAesIv)
        break
      case 'aesKey':
        setShowAesKey(!showAesKey)
        break
    }
  }

  const handlePinVerified = () => {
    setPinVerified(true)
    
    if (pendingAction) {
      switch (pendingAction) {
        case 'authKey':
          setShowAuthKey(true)
          break
        case 'moduleSecret':
          setShowModuleSecret(true)
          break
        case 'aesIv':
          setShowAesIv(true)
          break
        case 'aesKey':
          setShowAesKey(true)
          break
      }
      setPendingAction(null)
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Loader2 className="h-12 w-12 animate-spin text-purple-600" />
        <p className="text-gray-600 font-medium">Loading credentials...</p>
      </div>
    )
  }

  if (!credentials) {
    return (
      <div className="flex flex-col items-center justify-center h-96 space-y-4">
        <Shield className="h-16 w-16 text-gray-400" />
        <h2 className="text-xl font-semibold">No Credentials Found</h2>
        <Button onClick={loadCredentials} className="bg-purple-600">
          <RefreshCw className="h-4 w-4 mr-2" />
          Retry
        </Button>
      </div>
    )
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-pink-600 to-purple-700 bg-clip-text text-transparent mb-1">
            API Credentials
          </h1>
          <p className="text-gray-600 text-sm font-medium">Secure access keys for API integration</p>
        </div>
        <Button onClick={loadCredentials} variant="outline" className="border-2">
          <RefreshCw className="h-4 w-4 mr-2" />
          Refresh
        </Button>
      </div>

      <Card className="bg-gradient-to-br from-blue-50 to-purple-50 border-2 border-purple-200 shadow-md">
        <CardContent className="pt-6">
          <div className="flex items-start gap-3">
            <Info className="h-5 w-5 text-purple-600 mt-0.5 flex-shrink-0" />
            <div>
              <h3 className="font-bold text-purple-900 mb-2">Your API Credentials</h3>
              <p className="text-sm text-purple-800">
                These credentials are unique to your account. Use them for API integration. Keep them secure and never share publicly.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card className="border-2 border-purple-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-purple-50 to-pink-50 border-b-2 border-purple-100">
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2 text-purple-900">
              <Lock className="h-5 w-5" />
              API Credentials
            </CardTitle>
            <span className="text-xs bg-green-100 text-green-700 px-3 py-1 rounded-full font-semibold">Live Production</span>
          </div>
        </CardHeader>
        <CardContent className="pt-6 space-y-4">
          <div className="bg-gradient-to-r from-purple-50 to-pink-50 p-4 rounded-lg border-2 border-purple-200">
            <h3 className="font-semibold text-purple-900 mb-3 text-sm">Quick Access</h3>
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-white p-3 rounded-lg border shadow-sm">
                <p className="text-xs text-gray-600 mb-1 font-medium">Merchant ID</p>
                <div className="flex items-center justify-between">
                  <p className="font-mono font-bold text-purple-700 text-sm">{credentials.merchant_id}</p>
                  <Button variant="ghost" size="sm" onClick={() => handleCopy(credentials.merchant_id, 'Merchant ID')} className="h-7 w-7 p-0">
                    <Copy size={14} />
                  </Button>
                </div>
              </div>
              <div className="bg-white p-3 rounded-lg border shadow-sm">
                <p className="text-xs text-gray-600 mb-1 font-medium">Environment</p>
                <p className="font-mono font-bold text-green-700 text-sm">{credentials.environment}</p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="col-span-2 p-4 bg-gray-50 rounded-lg border-2">
              <Label className="text-sm font-semibold mb-2 block text-gray-700">Authorization Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    type={showAuthKey ? 'text' : 'password'}
                    value={credentials.authorization_key || 'N/A'}
                    readOnly
                    className="font-mono text-sm pr-10 border-2"
                  />
                  <button
                    onClick={() => handleToggleVisibility('authKey')}
                    className="absolute right-3 top-1/2 -translate-y-1/2 hover:text-purple-600 transition-colors"
                  >
                    {showAuthKey ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                <Button variant="outline" size="icon" onClick={() => handleCopy(credentials.authorization_key, 'Auth Key')} className="border-2">
                  <Copy size={18} />
                </Button>
              </div>
            </div>

            <div className="col-span-2 p-4 bg-gray-50 rounded-lg border-2">
              <Label className="text-sm font-semibold mb-2 block text-gray-700">Module Secret</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    type={showModuleSecret ? 'text' : 'password'}
                    value={credentials.module_secret || 'N/A'}
                    readOnly
                    className="font-mono text-sm pr-10 border-2"
                  />
                  <button
                    onClick={() => handleToggleVisibility('moduleSecret')}
                    className="absolute right-3 top-1/2 -translate-y-1/2 hover:text-purple-600 transition-colors"
                  >
                    {showModuleSecret ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                <Button variant="outline" size="icon" onClick={() => handleCopy(credentials.module_secret, 'Module Secret')} className="border-2">
                  <Copy size={18} />
                </Button>
              </div>
            </div>

            <div className="col-span-2 p-4 bg-purple-50 rounded-lg border-2 border-purple-200">
              <Label className="text-sm font-semibold text-purple-900 mb-1 block">Base URL</Label>
              <div className="flex items-center gap-2">
                <p className="font-mono text-sm text-purple-700 flex-1">{credentials.base_url}</p>
                <Button variant="outline" size="sm" onClick={() => handleCopy(credentials.base_url, 'Base URL')} className="border-2">
                  <Copy size={16} />
                </Button>
              </div>
            </div>

            <div className="p-4 bg-orange-50 rounded-lg border-2 border-orange-200">
              <Label className="text-sm font-semibold text-orange-900 mb-2 block">AES IV</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    type={showAesIv ? 'text' : 'password'}
                    value={credentials.aes_iv || 'N/A'}
                    readOnly
                    className="font-mono text-sm pr-10 border-2"
                  />
                  <button onClick={() => handleToggleVisibility('aesIv')} className="absolute right-3 top-1/2 -translate-y-1/2 hover:text-orange-600 transition-colors">
                    {showAesIv ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                <Button variant="outline" size="icon" onClick={() => handleCopy(credentials.aes_iv, 'AES IV')} className="border-2">
                  <Copy size={18} />
                </Button>
              </div>
            </div>

            <div className="p-4 bg-pink-50 rounded-lg border-2 border-pink-200">
              <Label className="text-sm font-semibold text-pink-900 mb-2 block">AES Key</Label>
              <div className="flex gap-2">
                <div className="relative flex-1">
                  <Input
                    type={showAesKey ? 'text' : 'password'}
                    value={credentials.aes_key || 'N/A'}
                    readOnly
                    className="font-mono text-sm pr-10 border-2"
                  />
                  <button onClick={() => handleToggleVisibility('aesKey')} className="absolute right-3 top-1/2 -translate-y-1/2 hover:text-pink-600 transition-colors">
                    {showAesKey ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
                <Button variant="outline" size="icon" onClick={() => handleCopy(credentials.aes_key, 'AES Key')} className="border-2">
                  <Copy size={18} />
                </Button>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card className="border-2 border-green-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-green-50 to-teal-50 border-b-2 border-green-100">
          <CardTitle className="flex items-center gap-2 text-green-900">
            <FileKey className="h-5 w-5" />
            AES Encryption Tool
          </CardTitle>
        </CardHeader>
        <CardContent className="pt-6">
          <Tabs value={encryptionMode} onValueChange={setEncryptionMode}>
            <TabsList className="grid w-full grid-cols-2 mb-6">
              <TabsTrigger value="encrypt">Encrypt</TabsTrigger>
              <TabsTrigger value="decrypt">Decrypt</TabsTrigger>
            </TabsList>
            <TabsContent value="encrypt" className="space-y-4">
              <div>
                <Label className="text-sm font-semibold text-gray-700">Plain Text</Label>
                <textarea
                  placeholder="Enter text..."
                  value={plainText}
                  onChange={(e) => setPlainText(e.target.value)}
                  className="w-full min-h-[120px] p-3 border-2 rounded-lg font-mono text-sm mt-2 focus:ring-2 focus:ring-green-500 focus:border-green-500"
                />
              </div>
              <div className="flex gap-3">
                <Button onClick={handleEncrypt} disabled={processing} className="bg-green-600 hover:bg-green-700">
                  {processing ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Lock className="h-4 w-4 mr-2" />}
                  Encrypt
                </Button>
                <Button onClick={() => { setPlainText(''); setEncryptedText('') }} variant="outline" className="border-2">Clear</Button>
              </div>
              {encryptedText && (
                <div>
                  <Label className="text-green-700 font-semibold text-sm">Encrypted Text</Label>
                  <div className="relative mt-2">
                    <textarea
                      value={encryptedText}
                      readOnly
                      className="w-full min-h-[120px] p-3 bg-green-50 border-2 border-green-300 rounded-lg font-mono text-sm"
                    />
                    <Button
                      onClick={() => handleCopy(encryptedText, 'Encrypted text')}
                      variant="outline"
                      size="sm"
                      className="absolute top-2 right-2 border-2"
                    >
                      <Copy size={16} />
                    </Button>
                  </div>
                </div>
              )}
            </TabsContent>
            <TabsContent value="decrypt" className="space-y-4">
              <div>
                <Label className="text-sm font-semibold text-gray-700">Encrypted Text</Label>
                <textarea
                  placeholder="Enter encrypted text..."
                  value={encryptedText}
                  onChange={(e) => setEncryptedText(e.target.value)}
                  className="w-full min-h-[120px] p-3 border-2 rounded-lg font-mono text-sm mt-2 focus:ring-2 focus:ring-teal-500 focus:border-teal-500"
                />
              </div>
              <div className="flex gap-3">
                <Button onClick={handleDecrypt} disabled={processing} className="bg-teal-600 hover:bg-teal-700">
                  {processing ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <ArrowRightLeft className="h-4 w-4 mr-2" />}
                  Decrypt
                </Button>
                <Button onClick={() => { setEncryptedText(''); setDecryptedText('') }} variant="outline" className="border-2">Clear</Button>
              </div>
              {decryptedText && (
                <div>
                  <Label className="text-teal-700 font-semibold text-sm">Decrypted Text</Label>
                  <div className="relative mt-2">
                    <textarea
                      value={decryptedText}
                      readOnly
                      className="w-full min-h-[120px] p-3 bg-teal-50 border-2 border-teal-300 rounded-lg font-mono text-sm"
                    />
                    <Button
                      onClick={() => handleCopy(decryptedText, 'Decrypted text')}
                      variant="outline"
                      size="sm"
                      className="absolute top-2 right-2 border-2"
                    >
                      <Copy size={16} />
                    </Button>
                  </div>
                </div>
              )}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      <PinVerificationDialog
        open={showPinDialog}
        onOpenChange={setShowPinDialog}
        onVerified={handlePinVerified}
        title="Verify PIN to View Credentials"
      />
    </div>
  )
}
