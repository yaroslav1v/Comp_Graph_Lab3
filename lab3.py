import numpy as np 
from PIL import Image, ImageOps
from random import * 
from math import *

def cord(x,y,x0,y0,x1,y1,x2,y2):
    lambda0 = ((x-x2)*(y1-y2)-(x1-x2)*(y-y2))/((x0-x2)*(y1-y2)-(x1-x2)*(y0-y2))
    lambda1 = ((x0-x2)*(y-y2)-(x-x2)*(y0-y2))/((x0-x2)*(y1-y2) - (x1 - x2) * (y0-y2))
    lambda2 = 1.0 -lambda0 - lambda1
    return(lambda0, lambda1, lambda2)

def draw(x0,y0,z0,x1,y1,z1,x2,y2,z2, normal,buf):
    light = [0,0,1]
    cos = np.dot(light,normal)
    if cos >=0: return
    xmin= floor(min(x0,x1,x2))
    ymin = floor(min(y0,y1,y2))
    xmax = ceil(max(x0,x1,x2))
    ymax = ceil(max(y0,y1,y2))
    
    if (xmin <0): xmin = 0
    if (ymin <0): ymin = 0
    if (xmax >1999): xmax = 1999
    if (ymax >1999): ymax = 1999
    
    color = int(cos * -255)
    color = max(0, min(color, 255))
    
    for x in range(int(xmin),int(xmax)+1):
        for y in range(int(ymin),int(ymax)+1):
            lambda0, lambda1, lambda2 = cord(x,y,x0,y0,x1,y1,x2,y2)
            if lambda0>0 and lambda1>0 and lambda2>0:
                z=lambda0*z0+lambda1*z1+lambda2*z2
                if z < buf[y,x]:
                    buf[y,x]=z
                    img_mat[y,x] = [color, color, color]

def calculate_normal(x0,y0,z0,x1,y1,z1,x2,y2,z2):
    v1=[x1-x0,y1-y0,z1-z0]
    v2=[x2-x0,y2-y0,z2-z0]
    normalvector=np.cross(v1,v2)
    norm = np.linalg.norm(normalvector)
    if norm == 0:
        return np.array([0,0,0])
    vec = normalvector/ norm
    return vec

def create_rotation_matrix(alpha, beta, gamma):
    Rx = np.array([[1, 0, 0],[0, cos(alpha), sin(alpha)],[0, -sin(alpha), cos(alpha)] ])
    Ry = np.array([[cos(beta), 0, sin(beta)],[0, 1, 0],[-sin(beta), 0, cos(beta)]])
    Rz = np.array([[cos(gamma), sin(gamma), 0],[-sin(gamma), cos(gamma), 0],[0, 0, 1]])
    R = np.dot(Rx, np.dot(Ry, Rz))
    return R

def projective_transform(vertices, aX, aY, u0, v0):
    transformed_vertices = []
    for vertex in vertices:
        X, Y, Z = vertex
        u = aX * X / Z + u0
        v = aY * Y / Z + v0
        transformed_vertices.append([u, v, Z])
    return transformed_vertices

def transform_vertices(vertices, alpha, beta, gamma, tx, ty, tz):

    R = create_rotation_matrix(alpha, beta, gamma)
    translation = np.array([tx, ty, tz])
    
    transformed_vertices = []
    for vertex in vertices:
        rotated_vertex = np.dot(R, vertex)
        transformed_vertex = rotated_vertex + translation
        transformed_vertices.append(transformed_vertex)
    
    return transformed_vertices

img_width, img_height = 2000, 2000
img_mat = np.zeros((img_height, img_width, 3), dtype=np.uint8) 
file = open('model_1.obj') 
vertices = []
poligons = []
buf = np.full((img_height, img_width), np.inf, dtype=np.float32)
alpha = 100
beta = 60  
gamma = 0
tx = 0      
ty = 0       
tz = 1
aX = 10000    
aY = 10000     
u0 = img_width // 2   
v0 = img_height // 2  

for s in file:
    s_list = s.split()
    if s_list[0]=='v':
        vertices.append([float(s_list[1]), float(s_list[2]), float(s_list[3])])
    if s_list[0]=='f':
        poligons.append([int(s_list[1].split('/')[0]), int(s_list[2].split('/')[0]), int(s_list[3].split('/')[0])])

transformed_vertices = transform_vertices(vertices, alpha, beta, gamma, tx, ty, tz)

projective_vertices = projective_transform(transformed_vertices, aX, aY, u0, v0)

for i in range(img_height): 
    for j in range(img_width): 
        img_mat[i,j] = [0, 0, 0]

for k in range(len(poligons)):

    x0 = projective_vertices[poligons[k][0]-1][0] 
    y0 = projective_vertices[poligons[k][0]-1][1] 
    z0 = projective_vertices[poligons[k][0]-1][2]  
    
    x1 = projective_vertices[poligons[k][1]-1][0]
    y1 = projective_vertices[poligons[k][1]-1][1]
    z1 = projective_vertices[poligons[k][1]-1][2]
    
    x2 = projective_vertices[poligons[k][2]-1][0]
    y2 = projective_vertices[poligons[k][2]-1][1]
    z2 = projective_vertices[poligons[k][2]-1][2]
    
    
    orig_x0 = transformed_vertices[poligons[k][0]-1][0]
    orig_y0 = transformed_vertices[poligons[k][0]-1][1]
    orig_z0 = transformed_vertices[poligons[k][0]-1][2]
    orig_x1 = transformed_vertices[poligons[k][1]-1][0]
    orig_y1 = transformed_vertices[poligons[k][1]-1][1]
    orig_z1 = transformed_vertices[poligons[k][1]-1][2]
    orig_x2 = transformed_vertices[poligons[k][2]-1][0]
    orig_y2 = transformed_vertices[poligons[k][2]-1][1]
    orig_z2 = transformed_vertices[poligons[k][2]-1][2]
    
    normal = calculate_normal(orig_x0, orig_y0, orig_z0, 
                             orig_x1, orig_y1, orig_z1, 
                             orig_x2, orig_y2, orig_z2)
    
    draw(x0, y0, z0, x1, y1, z1, x2, y2, z2, normal, buf)

img = Image.fromarray(img_mat, mode='RGB')
img = ImageOps.flip(img)
img.save('img2.png')