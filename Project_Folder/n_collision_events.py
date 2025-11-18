import helper_methods 
import math


"""Please read n_collisions_read tetx file"""
class Collison_Map:
    def __init__(self, gravity_class, show_data_process=False):
        self.show = show_data_process                                     
        self.grav = gravity_class
        self.T = self.grav.T #                                                        Seconds elapsed per frame 
        self.objects=gravity_class.objects
        self.data_process()

    def data_process(self):
        self.dir = {}
        self.message_dict, self.map_copy = {},{}
        self.all_events = self.step_i()
        self.distinct_events = self.step_ii()            
        self.event_map = self.step_iii() 
        self.grouped_events = self.step_iv() 
        self.show_data_process() 

    def step_i(self):    
        all_ids = []             #                                                                             ID values gathered according to proximity and relative direction of travel
        for n in self.objects:
            collision_ids = []
            if n.others is not None: 
                distances = [n.radial_distance[k] for k in range(len(n.others))] 
                for i in range(len(n.others)):
                    sum_radii = n.model_radius + n.others[i].model_radius
                    #
                    v_rel_curr = [n.others[i].v[k] - n.v[k] for k in range(2)]
                    v_closing = (v_rel_curr[0]**2 + v_rel_curr[1]**2)**0.5
                    s_rel_curr = n.rel_pos_vect[i]
                    s_next = [n.s[k] + n.v[k]*self.T for k in range(2)]
                    s_next_other = [n.others[i].s[k] + n.others[i].v[k]*self.T for k in range(2)]
                    s_rel_next = [s_next_other[k]-s_next[k] for k in range(2)]
                    #
                    unit_v_curr = helper_methods.calculate_unit(v=v_rel_curr)           
                    unit_s_curr = helper_methods.calculate_unit(v=s_rel_curr)
                    unit_s_next = helper_methods.calculate_unit(v=s_rel_next)
                    # 
                    direction_curr = helper_methods.scalar_product(unit_v_curr,unit_s_curr)
                    direction_next = helper_methods.scalar_product(unit_v_curr,unit_s_next)
                    direction_angle_curr = math.acos(direction_curr) #                                                                             ___________________12/11/2025 Previous update error now corrected_____________________
                    direction_dependent_distance = math.sin(direction_angle_curr)*v_closing*self.T #            Sine function is asymetric about the origin for direction_angle_curr = {-pi to pi} radians - better for direction sensitivity
                    direction_independent_distance = math.cos(direction_angle_curr)*v_closing*self.T #          Cosine function is symetric about the origin for direction_angle_curr= {-pi to pi} radians 
                    #
                    COLLIDING = [d for d in distances if d <= sum_radii - direction_dependent_distance]#                                                    near constrained by direction dependent equation                    
                    case_1 = COLLIDING==[] and direction_next >= 0 and direction_curr ==-1
                    case_2 = (len(COLLIDING) <1 and round(direction_curr) ==-1 and 
                              min(distances) <= sum_radii - direction_independent_distance)
                    #
                    if case_1:   COLLIDING.append(n.radial_distance[i])
                    elif case_2: COLLIDING.append(min(distances))#                                                    where cosine function serves particular test cases better 
                    if n.radial_distance[i] in COLLIDING: #
                        opp = sum_radii 
                        adj = n.radial_distance[i]
                        max_deflection_angle = direction_angle_curr-math.atan(opp/(adj+10E-30))
                        if math.sin(direction_angle_curr)<= math.sin(max_deflection_angle): #            _________________________________________________________________________________________                      
                            collision_ids.append(n.others[i].ID) 
                            collision_ids.append(n.ID)
                                          
            if len(collision_ids): all_ids.append(collision_ids)
        return all_ids

    def step_ii(self):#                                                                 Returns a list of unique ID values to be used as dictionary keys
        uniques_ids = []
        if len(self.all_events):      
            for n in self.all_events: 
                for i in n:        
                    if i not in uniques_ids: uniques_ids.append(i)
            return uniques_ids
        else: return None

    def step_iii(self):#                                                                Returns dictionary where each of its values (tuples conatining IDs) may contain the previous dictionary key.
        map, copy = {},{} #                                                             If so, objects stored as IDs in both current and previous dictionary value                                                            
        if self.distinct_events is not None: #                                          are in physical contact and should be amalgomated into the same tuple
            for i in self.distinct_events:
                k = []
                for n in self.all_events:
                    if n[0] == i:
                        for j in n:
                            if j not in k:
                                k.append(j)
                if len(k): map[i] = copy[i] = tuple(k)
            self.map_copy = copy
            return map
        else: return None

    def step_iv(self): #                                                                Itterates thru self.event_map and finds collects keys whose tuples contain common items
        collision_groups = [] #                                                         
        if self.event_map is not None:
            keys =  list(self.event_map.keys())
            for key in keys:
                values = list(self.event_map.pop(key)) 
                for i in self.event_map: 
                    if i in values:
                        for j in self.event_map[i]:
                            if j not in values: values.append(j)
                        self.event_map[i] = [] #                                       
                if len(values): collision_groups.append(values)
            return collision_groups
        else: return None

    def get_groups(self):#                                                             Method returns group of generator objects from which we can access the attributes                                       
        if self.grouped_events is not None: #                                          needed to calculate total mass, momentum and position of each group and corresponding  to new masses.                    
            generators = [[p for p in self.objects if p.ID in c] for c in self.grouped_events]
            for n in generators: 
                for i in n: 
                    if i in self.objects: self.objects.remove(i)
            return generators 
        else: return None

    def show_data_process(self):
        if self.grouped_events:
            if self.show and self.grav.show_count ==0: 
                self.grav.show_count=1
                data = [self.all_events, self.map_copy, self.grouped_events]
                messages = ['1)\nIDs registered for each colliding object:\n',
                            '2)\nMap of keys (distinct IDs) which are then grouped with other keys \nif their values contain a common ID:\n',
                            '3)\nArray containing lists of keys grouped together \nas mentioned above:\n']
                dict_ = {messages[i]:data[i] for i in range(len(data))}
                print('\n_________________________Data Process__________________________')
                for n in dict_:
                    print(n,dict_[n],'\n')
                print('_________________________________________________________________\n')
