
from dataclasses import dataclass

LAT, LON = 13.74, 100.53
TZ = "Asia/Bangkok"
WEATHER_START, WEATHER_END = "2017-01-01", "2019-12-31"   
PV_KWP = 100.0

TARIFF = dict(peak=3923.0, normal=2400.0, offpeak=1400.0)   
TARIFF_VERIFIED = False
SELL_PRICE = 0.0        

@dataclass
class Battery:
    E: float = 300.0         
    P: float = 100.0          
    eta_c: float = 0.95
    eta_d: float = 0.95
    smin_frac: float = 0.10
    smax_frac: float = 0.90
    kappa: float = 500.0      
    dt: float = 1.0           
    @property
    def smin(self): return self.smin_frac * self.E
    @property
    def smax(self): return self.smax_frac * self.E

    @property
    def s0(self): return 0.5 * self.E
