import { useState, useEffect } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Building, Eye, EyeOff, RefreshCw, CheckCircle, XCircle } from 'lucide-react'
import { toast } from 'sonner'
import adminAPI from '@/api/admin_api'
import { formatCurrency, formatDateTime } from '@/lib/utils'

export default function FundSettlement() {
  const [fundRequests, setFundRequests] = useState([])
  const [loading, setLoading] = useState(false)
  const [processingId, setProcessingId] = useState(null)

  useEffect(() => {
    fetchFundRequests()
  }, [])

  const fetchFundRequests = async () => {
    try {
      const response = await adminAPI.getFundRequests('PENDING')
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

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-700 bg-clip-text text-transparent mb-1">
          Fund Settlement
        </h1>
        <p className="text-gray-600 text-sm font-medium">Review and process pending fund settlement requests</p>
      </div>

      <Card className="border-2 border-emerald-100 shadow-lg">
        <CardHeader className="bg-gradient-to-r from-emerald-50 to-teal-50 border-b-2 border-emerald-100">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg font-bold text-emerald-900 flex items-center gap-2">
              <Building className="h-5 w-5" />
              Pending Fund Requests
            </CardTitle>
            <Button
              variant="ghost"
              size="sm"
              className="text-emerald-600 hover:text-emerald-900 hover:bg-emerald-100"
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
                <TableRow className="bg-gray-50">
                  <TableHead className="font-bold text-xs">REQUEST ID</TableHead>
                  <TableHead className="font-bold text-xs">MERCHANT NAME</TableHead>
                  <TableHead className="font-bold text-xs">MOBILE</TableHead>
                  <TableHead className="font-bold text-xs">EMAIL</TableHead>
                  <TableHead className="font-bold text-xs">AMOUNT</TableHead>
                  <TableHead className="font-bold text-xs">REQUESTED AT</TableHead>
                  <TableHead className="font-bold text-xs">REMARKS</TableHead>
                  <TableHead className="font-bold text-xs text-center">ACTIONS</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {fundRequests.length === 0 ? (
                  <TableRow>
                    <TableCell colSpan={8} className="text-center py-12 text-gray-500">
                      <div className="flex flex-col items-center gap-2">
                        <Building className="h-12 w-12 text-gray-300" />
                        <p className="font-medium">No pending requests</p>
                      </div>
                    </TableCell>
                  </TableRow>
                ) : (
                  fundRequests.map((request) => (
                    <TableRow key={request.id} className="hover:bg-emerald-50 transition-colors">
                      <TableCell className="font-mono text-xs font-medium">{request.request_id}</TableCell>
                      <TableCell className="text-sm font-medium">{request.full_name}</TableCell>
                      <TableCell className="text-sm">{request.mobile}</TableCell>
                      <TableCell className="text-sm">{request.email}</TableCell>
                      <TableCell className="font-semibold text-sm text-emerald-700">{formatCurrency(request.amount)}</TableCell>
                      <TableCell className="text-sm whitespace-nowrap">{formatDateTime(request.requested_at)}</TableCell>
                      <TableCell className="text-sm">{request.remarks || '-'}</TableCell>
                      <TableCell>
                        <div className="flex gap-2 justify-center">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleApprove(request.request_id)}
                            disabled={loading && processingId === request.request_id}
                            className="text-emerald-600 hover:text-emerald-700 hover:bg-emerald-50 border-2 border-emerald-300 h-8 shadow-sm hover:shadow transition-all"
                          >
                            <CheckCircle className="h-4 w-4" />
                          </Button>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleReject(request.request_id)}
                            disabled={loading && processingId === request.request_id}
                            className="text-red-600 hover:text-red-700 hover:bg-red-50 border-2 border-red-300 h-8 shadow-sm hover:shadow transition-all"
                          >
                            <XCircle className="h-4 w-4" />
                          </Button>
                        </div>
                      </TableCell>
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
