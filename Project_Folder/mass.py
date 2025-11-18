import math
import helper_methods
"""
Instances of the following class serves as data repository, with some prerequisite starting conditions."""       
class Mass:
    id = 0
    round_val = 2
    radius_scale = 1
    enlargement = 1
    
    def __init__(self, m=1, density=1, s=[0,0], v = [0,0], colour=(255,255,255)):
        self.ID = Mass.id
        Mass.id += 1
        self.m, self.density, self.colour = m, density, colour
        self.s = self.round_vector_elements(s, self.round_val)
        self.v = helper_methods.limit_velocity(v=v,speed_limit=2*10**5)
        self.object_radii_data()
        self.p = [self.m*self.v[0],self.m*self.v[1]]
        self.others, self.rel_pos_vect, self.radial_distance = None,None,None
        self.colliding, self.collision_cluster, self.collision_ids = False,None,None
        self.g, self.gR = None,None
    
    def object_radii_data(self):
        if self.m < 1: self.m = 1
        if self.enlargement < 1: self.enlargement = 1
        if self.enlargement > 3: self.enlargement = 3
        self.radius = self.calc_radius()
        self.model_radius = self.enlargement*self.radius
        if self.model_radius < 1: self.model_radius = 1
        self.dot_radius = self.apparent_radius()

    def round_vector_elements(self, w, round_to):
        return [round(w[0],round_to),round(w[1],round_to)]
    
    def calc_radius(self):
        return round((0.75*self.m/(self.density*math.pi))**(1/3),self.round_val)
    
    def apparent_radius(self):
        r = self.model_radius/self.radius_scale
        if r <= 1: return 1
        else: return r
