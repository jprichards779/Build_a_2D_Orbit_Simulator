import pygame
from pygame.locals import *
import random
import helper_methods 
from mass import *
from gravity import *

"""
Contains all methods to be executed in the gaming loop. """
class Main:
    # 1. ADJUSTABLE SETTINGS 
    T = 1000                      #                       The time elapsed during each frame (s/frame)
    width, height = 800, 700      #                       Screen dimensions (pixels)                                 
    scale_factor = 1.496*10**11   # (meters)              1 Astronomical unit - distance between Sun and Earth
    min_pos_change = 1            # (meters)              Must round all positions and time steps to same dp (MUST BE < 1 and > 0 for 'everyday' masses due to small gravity!)
    screen_size = 1.6             # (AU)                  Screen_size*scale_factor = virtual distance from center of the screen
    object_enlargement = 1        #                       Ranges from 1-3. Physically enlarges object radii for visibility (reducing their density as a side effect)
    #
    # 2. APPLYING SETTINGS
    rounding_precision = helper_methods.calc_rounding_value(min_pos_change)    
    Mass.radius_scale = 2*scale_factor*screen_size/width #               
    Mass.round_val = rounding_precision
    Mass.enlargement = object_enlargement   
    #    
    # 3. CREATING AN EXAMPLE INPUT SYSTEM                
    sf = scale_factor #                                                
    v_Earth = 29789                                               
    v_Merc = v_Earth*(1/0.37)**0.5           
    v_Ven = v_Earth*(1/0.72)**0.5             
    v_Mar = v_Earth*(1/1.5)**0.5
    v_Jup = v_Earth*(1/5.2)**0.5
    v_Sat = v_Earth*(1/9.5)**0.5
    v_Ura = v_Earth*(1/19)**0.5
    v_Nep = v_Earth*(1/30)**0.5  
    #
    Objects=[Mass(m=1.989*10**30, density=1408, s=[0,0],       v=[0,0],      colour=(255,255,255)),
             Mass(m=3.285*10**23, density=5429, s=[0.378*sf,0],v=[0,v_Merc], colour=(200,200,150)),
             Mass(m=4.867*10**24, density=5243, s=[0.72*sf,0], v=[0,v_Ven],  colour=(200,200,150)),
             Mass(m=5.972*10**24, density=5514, s=[sf,0],      v=[0,v_Earth],colour=(0,120,255)),                       
             Mass(m=6.389*10**23, density=3934, s=[-1.5*sf,0], v=[0,-v_Mar], colour=(240,120,90)),
             Mass(m=1.898*10**27, density=1326, s=[-5.2*sf,0], v=[0,-v_Jup], colour=(160,140,80)),
             Mass(m=5.972*10**24, density=687,  s=[9.5*sf,0],  v=[0,v_Sat], colour=(140,140,80)),
             Mass(m=8.681*10**25, density=1270, s=[19*sf,0],   v=[0,v_Ura],  colour=(0,90,140)),
             Mass(m=1.024*10**26, density=1638, s=[-30*sf,0],   v=[0,-v_Nep], colour=(0,90,240)),]
    #
    def __init__(self):
        self.testing = False
        self.recent_event_log, self.recent_event_times = [], []
        self.time_elapsed = 0 #                                   Equal to frame rate times the number of seconds elapsed in each frame (T)
        self.mouse_history, self.added = [],0
        pygame.init() 
        self.size = (Main.width, Main.height)
        self.icon = pygame.image.load('image.png')
        self.screen = pygame.display.set_mode(self.size)
        self.objects = helper_methods.object_check(Main.Objects) # []
        self.gravity = Gravity(self,test=self.testing)
        self.run = True

    def caption(self):
        title = f"2D Orbit Simulation | Time Elapsed (calendar years): {round(self.time_elapsed/(365*24*3600),2)}"
        pygame.display.set_caption(title)

    def draw_dot(self, colour=None, fade=0): 
        focal_position = [0,0]
        for point in self.objects:
            if colour==None: colour__ = point.colour
            else: colour__=colour
            point.s = [point.s[0]-focal_position[0], point.s[1]-focal_position[1]]
            default_screen_position = helper_methods.pygame_points(point.s, point.radius_scale, Main.width, Main.height)
            r = point.dot_radius
            if point.m > 10**30: r = point.dot_radius+fade
            pygame.draw.circle(self.screen, colour__, default_screen_position, r)

    def draw_objects(self): 
        self.screen.fill((0,0,0))
        self.draw_dot(colour=(0,2,20),fade=16)
        self.draw_dot(colour=(1,5,40),fade=9)
        self.draw_dot(colour=(10,40,140),fade=4)
        self.draw_dot(colour=(50,200,255),fade=1)
        self.draw_dot()

    def event_loop(self, mass_range=[10**28, 10**30]):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                    self.run = False
            if len(self.recent_event_log) >=2:
                self.recent_event_log = []
                self.recent_event_times=[]
            if event.type == MOUSEBUTTONDOWN:
                initial = pygame.mouse.get_pos()
                self.mouse_history.append(initial)
                self.recent_event_log.append(initial)
                self.recent_event_times.append(self.time_elapsed) 
            elif event.type == MOUSEBUTTONUP:
                final = pygame.mouse.get_pos()
                self.recent_event_log.append(final)
                self.recent_event_times.append(self.time_elapsed)
            if len(self.recent_event_log) == 2:
                event_count = self.mouse_history.count(self.recent_event_log[0])
                if self.recent_event_log[0] in self.mouse_history and event_count == 1:
                    t0, t1 = self.recent_event_times[0], self.recent_event_times[1]
                    pts1, pts2 = self.recent_event_log[0], self.recent_event_log[-1]
                    s0 = helper_methods.screen_to_astro_coordinates(pts1,self.width,self.height,Main.screen_size*Main.scale_factor)
                    s1 = helper_methods.screen_to_astro_coordinates(pts2,self.width,self.height,Main.screen_size*Main.scale_factor)
                    ds_x, ds_y = s1[0]-s0[0], s1[1]-s0[1]
                    dt = abs(t1-t0)
                    if dt >= 1000:  #             dt must be greater than zero to prevent ZeroDivisionError
                        [min_mass, max_mass] = mass_range
                        m = random.randrange(min_mass, max_mass)
                        colour = (255,250,200)
                        vx, vy = ds_x/dt, ds_y/dt
                        if self.screen_size <= 1: v = [vx,vy]
                        else: v = [vx/self.screen_size, vy/self.screen_size]
                        M = Mass(m=m, density=1700, s=s1, v=v, colour=colour) 
                        self.objects.append(M)
                        if self.testing: self.added+=M.m
                        self.mouse_history = []
    
    def main(self):
        pygame.display.set_icon(self.icon)
        while self.run:
            self.caption()                                 
            self.draw_objects()
            self.event_loop(mass_range=[10**29, 10**30])  
            self.gravity.execute()                         
            pygame.display.update() 
        pygame.quit()


if __name__ == '__main__': Main().main()
