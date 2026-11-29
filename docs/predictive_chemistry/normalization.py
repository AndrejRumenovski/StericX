"""Endpoint-specific normalization; censored observations never get pseudocounts."""
import math
R_KCAL=0.0019872042586408316


def apparent_energy_ratio(numerator,denominator,temperature_K):
    if temperature_K is None or not math.isfinite(temperature_K) or temperature_K<=0:
        raise ValueError('A documented positive temperature is required')
    if any(v is None for v in (numerator,denominator)):
        return dict(status='unquantified',value=None)
    if any(not math.isfinite(v) or v<0 for v in (numerator,denominator)):
        raise ValueError('Product measurements must be finite and nonnegative')
    if numerator==0 or denominator==0:
        return dict(status='censored_or_undefined',value=None,reason='Zero measurement is not a finite product ratio')
    return dict(status='measured_derived',value=R_KCAL*temperature_K*math.log(numerator/denominator),
        unit='kcal/mol',assumption='Kinetic product selectivity, common prefactors and no subsequent product equilibration; apparent energy only')


def apparent_energy_ee(ee_percent,temperature_K,rounding_half_width=0):
    if ee_percent is None:return dict(status='unquantified',value=None)
    if not -100<=ee_percent<=100 or rounding_half_width<0:raise ValueError('Invalid ee or rounding interval')
    result=apparent_energy_ratio(100+ee_percent,100-ee_percent,temperature_K)
    bounds=[]
    for ee in (max(-100,ee_percent-rounding_half_width),min(100,ee_percent+rounding_half_width)):
        bounds.append(apparent_energy_ratio(100+ee,100-ee,temperature_K)['value'])
    result['rounding_energy_bounds']=bounds
    result['bound_convention']='None means an unbounded censored endpoint, never zero energy'
    return result
