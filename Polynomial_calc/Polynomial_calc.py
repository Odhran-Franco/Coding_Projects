import math

class Polynomial:
    """ Defines a polynomial class"""
    def __init__(self, list_v):
        """Initialises the class with a list of variables""" 
        self.list_v = list_v  
        
    def polynomial_form(self): 
        """List of x^n strings from low to high"""
        list_x = []
        for v in range(len(self.list_v)):
            if v == 0:
                x =""           # stops x^0
                list_x.append(x) 
            elif v == 1:        # stops x^1
                x = "x"
                list_x.append(x)
            else:
                x = "x^" + str(v)
                list_x.append(x)
                
        return list_x

    def assign_variables(self): 
        """Joins variables to x_list and returns readable string"""
        poly_list = []
        for v in range(len(self.list_v)):
            k = self.list_v[v]
            if k == 0:
                x = ""              # Stops 0x^n
                poly_list.append(x)
            else:
                x = str(self.list_v[v]) + ((self.polynomial_form())[v])
                poly_list.append(x)

        list_f =[]
        for p in range(len(poly_list)):
            k = poly_list[p]
            if k == "":             # Gets rid of gaps in the output
                continue
            else:
                list_f.append(k)
        
        list_f.reverse()            # Prints string from high to low order
        x = list_f[0]
        for f in list_f[1:]:        # Joins the variables with +/-
            if f.startswith("-"):
                x += " - " + f[1:]  # Stops - (-i) from appearing
            else:
                x += " + " + f   
                
        return x
    
    def Poly_degree(self):  
        """Returns polynomial degree"""
        x = len(self.list_v)-1
        
        return x
    
    def adding_polynomials(self, b): 
        """Summs 2 polynomials"""
        if len(self.list_v) > len(b.list_v): # Finds higher order polynomial
            x = self.list_v
            y = b.list_v
        else:
            x = b.list_v
            y = self.list_v
            
        answer_l = []        
        
        for i in range(len(y)): # Summs the variables of each polynomial up to the range of the lower order one
            a = self.list_v[i] + b.list_v[i]
            answer_l.append(a)
        for i in range(len(y), len(x)): # Appends the summed variables with the remaining higher order variables
            a = x[i]
            answer_l.append(a)

        return  Polynomial(answer_l)
    
    def differentiation(self): 
        """Differentiates a polynomial"""
        list_dif = []
        for i in range(len(self.list_v)):   # Skips first term and generates new differentiated variable list
            if i == 0:
                continue
            else:                
                x = self.list_v[i]*(i)
            list_dif.append(x)
            
        return Polynomial(list_dif)
    
    def integration(self): 
        """Integrates a polynomial"""
        list_int = [2]  # 2 is the constant
        for v in range(len(self.list_v)):   # Generates integrated variable list
            a = self.list_v[v]/(v+1)
            list_int.append(a)   
            
        return Polynomial(list_int)
        

def main():
    """Runs the programme"""
    polynomial = Polynomial([2,0,4,-1,0,6])
    polynomial2 = Polynomial([-1,-3,0,4.5])
    polynomial3 = Polynomial([1,1,1,1,1])        
    h = polynomial.differentiation()
    x = polynomial2.assign_variables()
    y = polynomial2.adding_polynomials(polynomial).assign_variables()
    z = h.integration().assign_variables()
    f = polynomial.differentiation().assign_variables()
    g = polynomial.Poly_degree()

    print(z)
    
if __name__ == "__main__":
    main()