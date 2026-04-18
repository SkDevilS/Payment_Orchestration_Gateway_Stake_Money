import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { FileText, CheckCircle, XCircle, RefreshCw } from 'lucide-react'
import { toast } from 'sonner'
import adminAPI from '@/api/admin_api'
import { formatCurrency, formatDateTime } from '@/lib/utils'

export default function FundRequests() {
  const [fundRequests, setFundRequests] = useState([])
  const [loading, setLoading] = useState(false)
  const [processingId, setProcessingId] = useState(null)
  const [activeTab, setActiveTab] = useState('PENDING')

  useEffect(() => {
    fetchFundRequests()
  }, [activeTab])

  const fetchFundRequests = async () => {
    try {
      const response = await adminAPI.getFundRequests(activeTab)
      if (response.success) {
        setFundRequests(response.data)
      }
    } catch (error) {
      console.error('Error fetching fund requests:', error)
    }
  }

  const handleApprove = async (requestId) => {
    setProcessingId(requestId)
    setLoading(true)
    
    try {
      const response = await adminAPI.processFundRequest(requestId, {
        action: 'APPROVE',
        remarks: 'Approved by admin'
      })
      
      if (response.success) {
        toast.success('Fund request approved successfully!')
        fetchFundRequests()
      } else {
        toast.error(response.message || 'Approval failed')
      }
    } catch (error) {
      toast.error(error.message || 'An error occurred')
    } finally {
      setLoading(false)
      setProcessingId(null)
    }
  }

  const handleReject = async (requestId) => {
    setProcessingId(requestId)
    setLoading(true)
    
    try {
      const response = await adminAPI.processFundRequest(requestId, {
        action: 'REJECT',
        remarks: 'Rejected by admin'
      })
      
      if (response.success) {
        toast.success('Fund request rejected')
        fetchFundRequests()
      } else {
        toast.error(response.message || 'Rejection failed')
      }
    } catch (error) {
      toast.error(error.message || 'An error occurred')
    } finally {
      setLoading(false)
      setProcessingId(null)
    }
  }

  const pendingCount = fundRequests.filter(r => r.status === 'PENDING').length
  const approvedCount = fundRequests.filter(r => r.status === 'APPROVED').length
  const rejectedCount = fundRequests.filter(r => r.status === 'REJECTED').length

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">Fund Requests</h1>
        <p className="text-gray-600 text-sm font-medium">Manage merchant fund requests</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card className="border-2 border-amber-200 hover:shadow-lg transition-all">
          <CardContent className="pt-4">
            <p className="text-xs text-gray-600 font-medium">Pending Requests</p>
            <p className="text-2xl font-bold text-amber-600">{pendingCount}</p>
          </CardContent>
        </Card>
        <Card className="border-2 border-emerald-200 hover:shadow-lg transition-all">
          <CardContent className="pt-4">
            <p className="text-xs text-gray-600 font-medium">Approved</p>
            <p className="text-2xl font-bold text-emerald-600">{approvedCount}</p>
          </CardContent>
        </Card>
        <Card className="border-2 border-red-200 hover:shadow-lg transition-all">
          <CardContent className="pt-4">
            <p className="text-xs text-gray-600 font-medium">Rejected</p>
            <p className="text-2xl font-bold text-red-600">{rejectedCount}</p>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 border-b-2">
        <button
          onClick={() => setActiveTab('PENDING')}
          className={`px-5 py-2.5 font-semibold text-sm transition-colors relative ${
            activeTab === 'PENDING'
              ? 'text-purple-600 border-b-2 border-purple-600 -mb-0.5'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Pending
        </button>
        <button
          onClick={() => setActiveTab('APPROVED')}
          className={`px-5 py-2.5 font-semibold text-sm transition-colors relative ${
            activeTab === 'APPROVED'
              ? 'text-purple-600 border-b-2 border-purple-600 -mb-0.5'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Approved
        </button>
        <button
          onClick={() => setActiveTab('REJECTED')}
          className={`px-5 py-2.5 font-semibold text-sm transition-colors relative ${
            activeTab === 'REJECTED'
              ? 'text-purple-600 border-b-2 border-purple-600 -mb-0.5'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          Rejected
        </button>
      </div>

      <Card className="border-2 border-gray-200 shadow-lg">
        <CardHeader className="py-4">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg font-bold text-gray-800">Request History</CardTitle>
            <Button
              variant="ghost"
              size="sm"
              className="text-gray-600 hover:text-gray-900"
              onClick={fetchFundRequests}
            >
              <RefreshCw className="h-4 w-4" />
            </Button>
          </div>
        </CardHeader>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="font-bold text-xs">REQUEST ID</TableHead>
                  <TableHead className="font-bold text-xs">MERCHANT NAME</TableHead>
                  <TableHead className="font-bold text-xs">MOBILE</TableHead>
                  <TableHead className="font-bold text-xs">EMAIL</TableHead>
                  <TableHead className="font-bold text-xs">AMOUNT</TableHead>
                  <TableHead className="font-bold text-xs">REQUESTED AT</TableHead>
                  <TableHead className="font-bold text-xs">PROCESSED AT</TableHead>
                  <TableHead className="font-bold text-xs">REMARKS</TableHead>
                  {activeTab === 'PENDING' && <TableHead className="font-bold text-xs text-center">ACTIONS</TableHead>}
                </TableRow>
              </TableHeader>
              <TableBody>
                {fundRequests.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={activeTab === 'PENDING' ? 9 : 8} className="text-center py-8 text-gray-500">
                      No {activeTab.toLowerCase()} requests
                    </TableCell>
                  </TableRow>
                ) : (
                  fundRequests.map((request) => (
                    <TableRow key={request.id} className="hover:bg-gray-50">
                      <TableCell className="font-mono text-xs font-medium">{request.request_id}</TableCell>
                      <TableCell className="text-sm">{request.full_name}</TableCell>
                      <TableCell className="text-sm">{request.mobile}</TableCell>
                      <TableCell className="text-sm">{request.email}</TableCell>
                      <TableCell className="font-semibold text-sm">{formatCurrency(request.amount)}</TableCell>
                      <TableCell className="text-sm whitespace-nowrap">{formatDateTime(request.requested_at)}</TableCell>
                      <TableCell className="text-sm whitespace-nowrap">
                        {request.processed_at ? formatDateTime(request.processed_at) : '-'}
                      </TableCell>
                      <TableCell className="text-sm">{request.remarks || '-'}</TableCell>
                      {activeTab === 'PENDING' && (
                        <TableCell>
                          <div className="flex gap-2 justify-center">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => handleApprove(request.request_id)}
                              disabled={loading && processingId === request.request_id}
                              className="text-emerald-600 hover:text-emerald-700 hover:bg-emerald-50 border-2 h-8"
                            >
                              <CheckCircle className="h-4 w-4" />
                            </Button>
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => handleReject(request.request_id)}
                              disabled={loading && processingId === request.request_id}
                              className="text-red-600 hover:text-red-700 hover:bg-red-50 border-2 h-8"
                            >
                              <XCircle className="h-4 w-4" />
                            </Button>
                          </div>
                        </TableCell>
                      )}
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
