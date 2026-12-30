import math
import random
import os

class Vector3d(object):
    def __init__(self, x, y, z):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

class Atom(Vector3d):
    def __init__(self,x,y,z,r):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
        self.r = float(r)
        
    def __str__(self):
        return "[" + str(self.x) + ", " + str(self.y) + ", " + str(self.z) + ", r=" + str(self.r) + "]"
        
    def isInside(self,v):
        dx = v.x - self.x
        dy = v.y - self.y
        dz = v.z - self.z
        dis = math.sqrt(dx*dx + dy*dy + dz*dz)
        return dis <= self.r

class Molecule(list):
    def __init__(self,*args):
        list.__init__(self)
        for a in args:
            self.append(a)

    def __str__(self):
        s = ""
        for a in self:
            s += str(a) + "\n"
        return s

    def inInside(self, v):
        for atom in self:
            if atom.isInside(v):
                return True
        return False
            

    def fromFile(self,file):
        filein = open(file, "r") 
        atoms = []
        for line in filein:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            tokens = [t.strip() for t in line.split(",")]
            atom = Atom(
            float(tokens[2]),
            float(tokens[3]),
            float(tokens[4]),
            float(tokens[1])
            )
            self.append(atom)
        filein.close()
        return self

class BoundingBox(object):
    def __init__(self, molecule):
        self.xmin = float("inf")
        self.ymin = float("inf")
        self.zmin = float("inf")
        self.xmax = float("-inf")
        self.ymax = float("-inf")
        self.zmax = float("-inf")
        
        for x in molecule:
            self.xmin = min(self.xmin, x.x - x.r)             
            self.ymin = min(self.ymin, x.y - x.r)
            self.zmin = min(self.zmin, x.z - x.r)
            self.xmax = max(self.xmax, x.x + x.r)
            self.ymax = max(self.ymax, x.y + x.r)
            self.zmax = max(self.zmax, x.z + x.r)

    def volume(self):
        height = self.ymax - self.ymin
        width = self.xmax - self.xmin
        length = self.zmax - self.zmin
        volume_box = height * width * length
        return volume_box

    def getRandomPoint(self):
        x = random.uniform(self.xmin,self.xmax)
        y = random.uniform(self.ymin,self.ymax)
        z = random.uniform(self.zmin,self.zmax)
        return Vector3d(x, y, z)     

import matplotlib.pyplot as plt

file = input("File : ")
file_path = os.path.join(os.path.dirname(__file__), file)

mol = Molecule().fromFile(file_path)
print("Molecule is \n" + str(mol))

box = BoundingBox(mol)
volume_box = box.volume()

maxpoint = int(input("Number of points : "))
plotInterval = maxpoint/100
xData = []
yData = []
p = 0
i = 0

while p < maxpoint:
    p += 1
    v = box.getRandomPoint()
    if mol.inInside(v):
        i +=1

    if p % plotInterval == 0:
        estimate = volume_box*(i/p)
        xData.append(p)
        yData.append(estimate)
        
volume_Molecule = volume_box*(i/p)
print("Final estimate is : " + str(volume_Molecule) +" Angstroms cubed")
plt.plot(xData,yData)
plt.ylim(0.9*estimate,1.1*estimate)
plt.title("Estimate of volume for " + str(maxpoint) + " points.")
plt.show()
