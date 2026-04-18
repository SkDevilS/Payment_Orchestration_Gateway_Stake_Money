import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../../components/ui/card';
import { Button } from '../../components/ui/button';
import { Label } from '../../components/ui/label';
import { toast } from 'sonner';
import adminAPI from '../../api/admin_api';

export default function ServiceRouting() {
  const [activeTab, setActiveTab] = useState('SINGLE_USER');
  const [routes, setRoutes] = useState([]);
  const [merchants, setMerchants] = useState([]);
  const [pgPartners, setPgPartners] = useState([]);
  const [selectedMerchant, setSelectedMerchant] = useState('');
  const [loading, setLoading] = useState(true);
  
  const [selectedPayinGateways, setSelectedPayinGateways] = useState([]);
  const [selectedPayoutGateways, setSelectedPayoutGateways] = useState([]);

  useEffect(() => {
    fetchInitialData();
  }, []);

  useEffect(() => {
    if (activeTab === 'SINGLE_USER' && selectedMerchant) {
      fetchMerchantRoutes();
    } else if (activeTab === 'ALL_USERS') {
      fetchAllUsersRoutes();
    }
  }, [activeTab, selectedMerchant]);

  const fetchInitialData = async () => {
    try {
      setLoading(true);
      const [routesRes, merchantsRes, partnersRes] = await Promise.all([
        adminAPI.getServiceRouting(),
        adminAPI.getMerchantsForRouting(),
        adminAPI.getPGPartners()
      ]);

      if (routesRes.success) {
        setRoutes(routesRes.routes);
      }
      
      if (merchantsRes.success) {
        setMerchants(merchantsRes.merchants || []);
      }
      
      if (partnersRes.success) {
        setPgPartners(partnersRes.partners || []);
      }
      
      fetchAllUsersRoutes();
    } catch (error) {
      toast.error('Failed to load data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAllUsersRoutes = () => {
    const payinActive = routes
      .filter(r => r.service_type === 'PAYIN' && r.routing_type === 'ALL_USERS' && r.is_active)
      .map(r => r.pg_partner);
    
    const payoutActive = routes
      .filter(r => r.service_type === 'PAYOUT' && r.routing_type === 'ALL_USERS' && r.is_active)
      .map(r => r.pg_partner);
    
    setSelectedPayinGateways(payinActive);
    setSelectedPayoutGateways(payoutActive);
  };

  const fetchMerchantRoutes = () => {
    if (!selectedMerchant) {
      setSelectedPayinGateways([]);
      setSelectedPayoutGateways([]);
      return;
    }

    const payinActive = routes
      .filter(r => 
        r.service_type === 'PAYIN' && 
        r.routing_type === 'SINGLE_USER' && 
        r.merchant_id === selectedMerchant &&
        r.is_active
      )
      .map(r => r.pg_partner);
    
    const payoutActive = routes
      .filter(r => 
        r.service_type === 'PAYOUT' && 
        r.routing_type === 'SINGLE_USER' && 
        r.merchant_id === selectedMerchant &&
        r.is_active
      )
      .map(r => r.pg_partner);
    
    setSelectedPayinGateways(payinActive);
    setSelectedPayoutGateways(payoutActive);
  };

  const handlePayinToggle = async (gatewayId) => {
    if (activeTab === 'SINGLE_USER' && !selectedMerchant) {
      toast.error('Please select a merchant first');
      return;
    }

    const isCurrentlySelected = selectedPayinGateways.includes(gatewayId);
    
    if (isCurrentlySelected) {
      toast.info('This gateway is already active. Select another gateway to switch.');
      return;
    }

    try {
      const existingRoute = routes.find((r) => {
        return r.service_type === 'PAYIN' && 
               r.routing_type === activeTab && 
               r.pg_partner === gatewayId &&
               (activeTab === 'ALL_USERS' || r.merchant_id === selectedMerchant);
      });
      
      if (existingRoute) {
        await adminAPI.updateServiceRouting(existingRoute.id, { isActive: true });
      } else {
        await adminAPI.createServiceRouting({
          merchantId: activeTab === 'SINGLE_USER' ? selectedMerchant : null,
          serviceType: 'PAYIN',
          routingType: activeTab,
          pgPartner: gatewayId,
          priority: 1
        });
      }
      
      setSelectedPayinGateways([gatewayId]);
      toast.success(`Switched to ${gatewayId} gateway`);
      
      const routesRes = await adminAPI.getServiceRouting();
      if (routesRes.success) {
        setRoutes(routesRes.routes);
      }
    } catch (error) {
      toast.error('Failed to update gateway');
      console.error(error);
    }
  };

  const handlePayoutToggle = async (gatewayId) => {
    if (activeTab === 'SINGLE_USER' && !selectedMerchant) {
      toast.error('Please select a merchant first');
      return;
    }

    const isCurrentlySelected = selectedPayoutGateways.includes(gatewayId);
    
    if (isCurrentlySelected) {
      toast.info('This gateway is already active. Select another gateway to switch.');
      return;
    }

    try {
      const existingRoute = routes.find((r) => {
        return r.service_type === 'PAYOUT' && 
               r.routing_type === activeTab && 
               r.pg_partner === gatewayId &&
               (activeTab === 'ALL_USERS' || r.merchant_id === selectedMerchant);
      });
      
      if (existingRoute) {
        await adminAPI.updateServiceRouting(existingRoute.id, { isActive: true });
      } else {
        await adminAPI.createServiceRouting({
          merchantId: activeTab === 'SINGLE_USER' ? selectedMerchant : null,
          serviceType: 'PAYOUT',
          routingType: activeTab,
          pgPartner: gatewayId,
          priority: 1
        });
      }
      
      setSelectedPayoutGateways([gatewayId]);
      toast.success(`Switched to ${gatewayId} gateway`);
      
      const routesRes = await adminAPI.getServiceRouting();
      if (routesRes.success) {
        setRoutes(routesRes.routes);
      }
    } catch (error) {
      toast.error('Failed to update gateway');
      console.error(error);
    }
  };

  const handleTabChange = (tab) => {
    setActiveTab(tab);
    setSelectedMerchant('');
    setSelectedPayinGateways([]);
    setSelectedPayoutGateways([]);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-purple-600 mx-auto mb-3"></div>
          <p className="text-gray-600 font-medium text-sm">Loading service routing...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-5" style={{ fontFamily: 'Inter, sans-serif' }}>
      <div>
        <h1 className="text-3xl font-bold bg-gradient-to-r from-purple-600 via-indigo-600 to-blue-600 bg-clip-text text-transparent mb-1">
          Service Routing
        </h1>
        <p className="text-gray-600 text-sm font-medium">Configure payment gateway routing for merchants</p>
      </div>

      <div className="flex gap-2">
        <Button
          variant={activeTab === 'SINGLE_USER' ? 'default' : 'outline'}
          onClick={() => handleTabChange('SINGLE_USER')}
          className={activeTab === 'SINGLE_USER' 
            ? 'bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold px-5 shadow-lg text-sm' 
            : 'bg-white border-2 border-gray-300 font-semibold px-5 hover:border-purple-400 text-sm'}
        >
          Single User Routing
        </Button>
        <Button
          variant="outline"
          disabled
          className="bg-gray-100 text-gray-400 cursor-not-allowed opacity-50 border-2 border-gray-200 font-semibold px-5 text-sm"
        >
          All User Routing (Coming Soon)
        </Button>
      </div>

      <div>
        {activeTab === 'SINGLE_USER' && (
          <Card className="border-2 border-purple-200 shadow-lg mb-5">
            <CardHeader className="bg-gradient-to-r from-purple-50 to-indigo-50 border-b-2 border-purple-200 py-3">
              <h3 className="text-lg font-bold text-gray-800">Select Merchant</h3>
            </CardHeader>
            <CardContent className="pt-4">
              <Label className="text-sm font-semibold text-gray-700 mb-2 block">Choose a merchant to configure their payment routing</Label>
              <select
                value={selectedMerchant}
                onChange={(e) => setSelectedMerchant(e.target.value)}
                className="w-full max-w-2xl border-2 border-gray-300 rounded-lg p-2.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-purple-500 bg-white shadow-sm"
              >
                <option value="">-- Select Merchant --</option>
                {merchants.map((merchant) => (
                  <option key={merchant.merchant_id} value={merchant.merchant_id}>
                    {merchant.full_name} ({merchant.merchant_id})
                  </option>
                ))}
              </select>
            </CardContent>
          </Card>
        )}

        {(activeTab === 'ALL_USERS' || selectedMerchant) && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <Card className="border-2 border-emerald-200 shadow-lg hover:shadow-xl transition-shadow">
              <CardHeader className="bg-gradient-to-r from-emerald-50 to-teal-50 border-b-2 border-emerald-200 py-3">
                <h3 className="text-lg font-bold text-gray-800">UPI/QR (Payin)</h3>
              </CardHeader>
              <CardContent className="pt-4">
                <p className="text-xs text-gray-600 mb-4 font-medium bg-blue-50 p-2.5 rounded-lg border border-blue-200">
                  ℹ️ Select ONE payment gateway (only one can be active at a time)
                </p>
                <div className="space-y-3">
                  {pgPartners.length === 0 ? (
                    <p className="text-gray-500 text-sm text-center py-6">No payment gateways available</p>
                  ) : (
                    pgPartners
                      .filter(gateway => gateway.supports.includes('PAYIN'))
                      .map((gateway) => (
                        <div key={gateway.id} className={`flex items-center space-x-3 p-3 rounded-lg border-2 transition-all cursor-pointer ${
                          selectedPayinGateways.includes(gateway.id) 
                            ? 'bg-emerald-50 border-emerald-500 shadow-md' 
                            : 'bg-white border-gray-200 hover:border-emerald-300'
                        }`}>
                          <input
                            type="radio"
                            id={`payin-${gateway.id}`}
                            name="payin-gateway"
                            checked={selectedPayinGateways.includes(gateway.id)}
                            onChange={() => handlePayinToggle(gateway.id)}
                            className="w-4 h-4 text-emerald-600 focus:ring-emerald-500 cursor-pointer"
                          />
                          <label
                            htmlFor={`payin-${gateway.id}`}
                            className="text-sm font-semibold leading-none cursor-pointer flex-1"
                          >
                            {gateway.name}
                          </label>
                          {selectedPayinGateways.includes(gateway.id) && (
                            <span className="text-xs font-bold text-emerald-600 bg-emerald-100 px-2 py-0.5 rounded-full">ACTIVE</span>
                          )}
                        </div>
                      ))
                  )}
                </div>
              </CardContent>
            </Card>

            <Card className="border-2 border-blue-200 shadow-lg hover:shadow-xl transition-shadow">
              <CardHeader className="bg-gradient-to-r from-blue-50 to-indigo-50 border-b-2 border-blue-200 py-3">
                <h3 className="text-lg font-bold text-gray-800">Payout</h3>
              </CardHeader>
              <CardContent className="pt-4">
                <p className="text-xs text-gray-600 mb-4 font-medium bg-blue-50 p-2.5 rounded-lg border border-blue-200">
                  ℹ️ Select ONE payment gateway (only one can be active at a time)
                </p>
                <div className="space-y-3">
                  {pgPartners.length === 0 ? (
                    <p className="text-gray-500 text-sm text-center py-6">No payment gateways available</p>
                  ) : (
                    pgPartners
                      .filter(gateway => gateway.supports.includes('PAYOUT'))
                      .map((gateway) => (
                        <div key={gateway.id} className={`flex items-center space-x-3 p-3 rounded-lg border-2 transition-all cursor-pointer ${
                          selectedPayoutGateways.includes(gateway.id) 
                            ? 'bg-blue-50 border-blue-500 shadow-md' 
                            : 'bg-white border-gray-200 hover:border-blue-300'
                        }`}>
                          <input
                            type="radio"
                            id={`payout-${gateway.id}`}
                            name="payout-gateway"
                            checked={selectedPayoutGateways.includes(gateway.id)}
                            onChange={() => handlePayoutToggle(gateway.id)}
                            className="w-4 h-4 text-blue-600 focus:ring-blue-500 cursor-pointer"
                          />
                          <label
                            htmlFor={`payout-${gateway.id}`}
                            className="text-sm font-semibold leading-none cursor-pointer flex-1"
                          >
                            {gateway.name}
                          </label>
                          {selectedPayoutGateways.includes(gateway.id) && (
                            <span className="text-xs font-bold text-blue-600 bg-blue-100 px-2 py-0.5 rounded-full">ACTIVE</span>
                          )}
                        </div>
                      ))
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {activeTab === 'SINGLE_USER' && !selectedMerchant && (
          <Card className="border-2 border-gray-200 shadow-lg">
            <CardContent className="pt-4">
              <div className="text-center py-10">
                <div className="w-14 h-14 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <svg className="w-7 h-7 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                </div>
                <p className="text-gray-600 text-base font-medium">
                  Please select a merchant to configure their payment gateway routing
                </p>
              </div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
