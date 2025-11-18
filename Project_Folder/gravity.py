from n_collision_events import *
from mass import*

"""
Recieves instances of Mass class and is responsible for calculating and updating 
motion and position attributes for each object. """
class Gravity:
    G = 6.674*10**-11                 #                          Gravitational contant
    
    def __init__(self, main, test=False): 
        self.test = test
        self.main = main
        self.show_count = 0
        self.objects = main.objects
        self.limit_time_step()        
        self.T = round(self.main.T,self.main.rounding_precision)
        
    def execute(self):                  #                        
        for n in self.objects:
            self.trim_data(1.5, n)      #                        Deletes objects whose distance corresponds to 2 time the screen_width)
            self.locate_surrounding_objects(n) #                 Gets all other objects surrounding current one.
            self.relative_positions(n)  #                        Position vector and distance between each object is calculated
            self.update_g_vectors(n)    
            self.calc_g_resultant(n)    #                        Net acceleration due to gravity
        self.update_velocity()          #                        Updates velocity to account for acceleration due to gravity
        self.new_mass_formation()       #                        Deletes colliding objects and substitutes them for larger masses where collision is found. 
        self.update_position()          #                        Calculates the the upcoming position elements of the objects
        self.main.time_elapsed+=self.T  

    def limit_time_step(self):    #                              Large time steps compromise the accuracy of vector equations which calculate orbital positions.
        self.main.T = abs(self.main.T)   
        if not self.test: 
            if self.main.T > 10**5: self.main.T = 10**5 #        Vector equations for orbits are only supposed to work for small time steps, so it's best to impose a limit. 

    def trim_data(self,overshoot, n): 
        if not self.test:
            r_ = (n.s[0]**2+n.s[1]**2)**0.5
            v_mag = (n.v[0]**2+n.v[1]**2)**0.5
            s_r = self.main.screen_size*self.main.scale_factor
            if self.main.T > 10000:
                s_r = self.main.screen_size*self.main.scale_factor + v_mag*self.T
            if r_ > overshoot*(s_r): self.objects.remove(n)

    def locate_surrounding_objects(self,n):
        others = []
        for i in self.objects:
            if i!=n: 
                others.append(i)
        n.others=others

    def relative_positions(self,n):
        rel_pos, radial_distance = [], []
        for i in n.others:
            if i != n:
                sx, sy = i.s[0] - n.s[0], i.s[1] - n.s[1]
                rel_pos.append([sx,sy])
                distance = (sx**2+sy**2)**0.5
                radial_distance.append(distance)
        n.screen_position = helper_methods.pygame_points(n.s, n.radius_scale, self.main.width, self.main.height)
        n.rel_pos_vect = rel_pos
        n.radial_distance = radial_distance

    def update_g_vectors(self,n):
        if n.others is not None:
            result = []
            for k in range(len(n.radial_distance)):
                sum_radii = n.radius + n.others[k].radius
                gx = round(self.G*n.others[k].m*n.rel_pos_vect[k][0]/(n.radial_distance[k]**3 +10E-30),30) # Becomes a inverse cubic function of vector magnitude when written in vector form.
                gy = round(self.G*n.others[k].m*n.rel_pos_vect[k][1]/(n.radial_distance[k]**3 +10E-30),30)   
                if n.g is None:
                    if n.radial_distance[k] < sum_radii: result.append([0,0])
                else: result.append([gx,gy])
            n.g = result

    def calc_g_resultant(self,n):
        if n.others is not None:
            gR_x, gR_y = 0,0
            if n.g!=[0,0]:
                for i in n.g:
                    gR_x += i[0]
                    gR_y += i[1]
            n.gR = [gR_x, gR_y]

    def update_velocity(self):
        for n in self.objects:
            if n.gR is not None:
                n.v[0] += n.gR[0]*self.T
                n.v[1] += n.gR[1]*self.T

    def update_position(self):
        for n in self.objects:
            n.s[0] += n.v[0]*self.T
            n.s[1] += n.v[1]*self.T
            n.s= n.round_vector_elements([n.s[0],n.s[1]], 
            self.main.rounding_precision) #                                 All updated positions must be rounded to accurately assess where/whe collsions occur

    def new_mass_formation(self):  
        collided = Collison_Map(self, show_data_process=False).get_groups() 
        if collided is not None: 
            for cluster in collided:    
                masses = [n.m for n in cluster]               
                ind = masses.index(max(masses))
                m_final = sum([n.m for n in cluster])
                colour = cluster[ind].colour
                if m_final >10**30: colour = (255,255,255)
                if m_final >10**32: colour = (255,250,250)
                CoM_x = sum([n.s[0]*n.m for n in cluster])/m_final# Center of mass vector components
                CoM_y = sum([n.s[1]*n.m for n in cluster])/m_final
                s_final = [CoM_x, CoM_y]
                p_final = [sum([n.p[0] for n in cluster]), sum([n.p[1] for n in cluster])]
                v_final = [n/m_final for n in p_final] 
                density = sum([n.density*n.m for n in cluster])/m_final
                M = Mass(m=m_final, density=density, s=s_final, v=v_final, colour=colour)
                self.objects.append(M)  