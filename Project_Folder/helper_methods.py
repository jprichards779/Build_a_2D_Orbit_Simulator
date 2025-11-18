import math

def calculate_unit(v=[0,0]): #                                                      Calculates the direction of a given vector     
    x,y=v[0],v[1]
    v_mag = (x**2+y**2)**0.5
    if v_mag != 0: 
        return [x/v_mag, y/v_mag]
    else: return [0,0]

def scalar_product(v1=[0,0],v2=[0,0]):
    result = sum([v1[i]*v2[i] for i in range(2)])
    if result > 1: result=1
    if result <-1: result = -1
    return result

def pygame_points(u=[0,0], scale=1, width=100, height=100):                        # Creates tuple pair from a position vector
    return (u[0]/scale + width/2, -u[1]/scale + height/2)

def screen_to_astro_coordinates(tuple_=(0, 0), width=1, height=1, screen_scale=1): # Converts tuple pair into position vector
    position = []
    x = screen_scale*(-1 + 2*tuple_[0]/width)
    y = -screen_scale*(2*tuple_[1]-height)/width
    position = [x, y]
    return position
    
def calc_rounding_value(smallest_division=1):
    assert smallest_division > 0
    if smallest_division >1: smallest_division=1
    return int(abs(math.log10(smallest_division)))

def object_check(objects=[]):
    if len(objects): return [n for n in objects if n.m > 10**10]
    else: return objects

def limit_velocity(v=[0,0], speed_limit = 0):
    magnitude = sum(k**2 for k in v)**0.5
    if magnitude > speed_limit: magnitude = speed_limit
    unit_vector = calculate_unit(v=v)
    return [magnitude*k for k in unit_vector]