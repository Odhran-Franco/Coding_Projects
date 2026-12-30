import math
import random
import matplotlib.pyplot as plt
from multiprocessing import Pool, cpu_count
import time


class Vector3d(object):
    def __init__(self, x, y, z):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def copy(self): # Copy a vector
        return Vector3d(self.x, self.y, self.z)

    def magnitude(self): # Magnitude of a vector
        return math.sqrt(self.x*self.x + self.y*self.y + self.z*self.z)

    def normalise(self): # To normalise a vector
        mag = self.magnitude()
        if mag != 0.0:
            self.x /= mag
            self.y /= mag
            self.z /= mag

    def add(self, b): # Sum of vectors 
        return Vector3d(self.x + b.x, self.y + b.y, self.z + b.z)

    def addTo(self, b): # Modify a vector with a sum
        self.x += b.x
        self.y += b.y
        self.z += b.z

    def dot(self, b): # Find the dot product of 2 vectors
        return self.x*b.x + self.y*b.y + self.z*b.z

    def cross(self, b): # Find the cross product of 2 vectors
        return Vector3d(
            self.y*b.z - self.z*b.y,
            self.z*b.x - self.x*b.z,
            self.x*b.y - self.y*b.x
        )

    def scale(self, b): # Multiply the magnitude of a vector
        return Vector3d(self.x * b, self.y * b, self.z * b)

    def angular_sep(self, b): # Find the angular separation between 2 vectors
        self = self.copy()
        self.normalise()        
        b = b.copy()
        b.normalise()
        
        dot = max(-1, min(self.dot(b), 1))
        theta = math.acos(dot)
        return math.degrees(theta)
    
    @staticmethod
    def random_unit_vector(): # Generate a randomly oriented unit vector
        z = random.uniform(-1.0, 1.0)
        phi = random.uniform(0.0, 2.0 * math.pi)
        r = math.sqrt(1.0 - z*z)
        return Vector3d(r * math.cos(phi), r * math.sin(phi), z)

    def scaled_random(self, speedrange_min, speedrange_max): # Scale a vector(unit vector) by a random amount
        direction = Vector3d.random_unit_vector()
        speed = random.uniform(speedrange_min, speedrange_max)
        self.x = direction.x * speed
        self.y = direction.y * speed
        self.z = direction.z * speed

    @staticmethod
    def rotate(v, k, angle_rad): # Uses Rodrigues rotation formula to rotate a vector around its axis
        k = k.copy() # both k and v are unit vectors
        k.normalise()
        
        cos_a = math.cos(angle_rad)
        sin_a = math.sin(angle_rad)
        
        # v_rot = v*cos(a) + (k × v)*sin(a) + k*(k·v)*(1 - cos(a))
        v_rot = v.scale(cos_a).add(k.cross(v).scale(sin_a)).add(k.scale(k.dot(v)*(1 - cos_a)))

        return v_rot

class Particle:
    def __init__(self, x, y, z):
        self.position = Vector3d(x, y, z)
        self.velocity = Vector3d(0, 0, 0)
        self.velocity.scaled_random(1.0, 2.0)


class Detector:
    def __init__(self, x, y, z, normal, area, shape="square"):
        self.position = Vector3d(x, y, z)
        self.normal = normal.copy()
        self.area = area
        self.shape = shape
        self.geometry()

    def geometry(self): # Define shape parameters for initialization
        match self.shape:
            case "square":
                self.side = math.sqrt(self.area)
            case "circle":
                self.radius = math.sqrt(self.area/math.pi)
            case "hexagon":
                self.side = math.sqrt(2 * self.area / (3 * math.sqrt(3)))
                self.h = math.sqrt(3) * self.side / 2 # Half as it makes defining boundaries easier
            case _:
                raise ValueError("Unknown detector shape")

    def is_hit(self, particle): # Does a particle hit the detector
        x_axis = self.normal.cross(Vector3d(0, 0, 1)) # Vector perpendicular to the normal
        if x_axis.magnitude() < 1e-6:
            x_axis = self.normal.cross(Vector3d(0, 1, 0)) # In case normal is parallel to vector(0,0,1)
        x_axis.normalise()

        y_axis = self.normal.cross(x_axis) # Vector perpendicular to both the x_axis and the normal
        y_axis.normalise()

        p0 = particle.position.copy()
        v = particle.velocity
        n = self.normal
        C = self.position

        denom = v.dot(n)
        if abs(denom) < (1e-10): # Check if particle misses
            return False

        t = C.add(p0.scale(-1)).dot(n) / denom # Time of intersection
        if t < 0:
            return False

        hit_position = p0.add(v.scale(t))
        rel = hit_position.add(C.scale(-1)) # Vector from detector centre to hit - point

        x_rel = rel.dot(x_axis) # Project in 2D
        y_rel = rel.dot(y_axis)

        match self.shape: # Construct dimensions
            case "square":
                return -self.side/2 <= x_rel <= self.side/2 and -self.side/2 <= y_rel <= self.side/2
            case "circle":
                return x_rel**2 + y_rel**2 <= self.radius**2
            case "hexagon":
                ax = abs(x_rel) # Uses abs as a hexagon is symmetric around both axes
                ay = abs(y_rel)

                # Test for box containing hexagon
                if ax > self.side:
                    return False
                if ay > self.h:
                    return False

                # Test diagonal edges with hexagon edge function
                if (math.sqrt(3) * ax + ay) > math.sqrt(3) * self.side:
                    return False

                return True
            case _:
                print("Unknown shape")
                return False


class Obstacle:
    def __init__(self, centre, radius, holes):
        self.centre = centre.copy()
        self.radius = radius
        self.holes = holes

    def block_p(self, particle):
        rel = self.centre.add(particle.position.scale(-1)) # Relative vector from obstacle sphere center to particle
        v = particle.velocity

        a = v.dot(v)
        if abs(a) < 1e-6: # Checks of velocity is 0
            return False
        b = 2 * rel.dot(v)
        c = rel.dot(rel) - self.radius**2
        discriminant = b**2 - 4*a*c
        if discriminant < 0: # Complex root (particle trajectory outside sphere)
            return False

        sqrt_disc = math.sqrt(discriminant)
        t1 = (-b - sqrt_disc) / (2*a)
        t2 = (-b + sqrt_disc) / (2*a)
        t = min(t1, t2) # Time for particle to hit obstacle

        if t < 0:
            t = max(t1, t2)
            if t < 0:
                return False

        hit_point = particle.position.add(v.scale(t))
        rel_hit = hit_point.add(self.centre.scale(-1)) # Vector from sphere center to hit point

        r = rel_hit.magnitude()
        if abs(r) < 1e-10: # Avoids particle hitting with its backwards trajectory
            return False
        z_over_r = rel_hit.z / r
        z_over_r = max(-1.0, min(1.0, z_over_r))  
        theta = math.degrees(math.acos(z_over_r)) # Hit point in polar coordinates 
        phi = math.degrees(math.atan2(rel_hit.y, rel_hit.x))

        for theta_h, phi_h, ang_radius in self.holes:
            cos_ang = (
                math.sin(math.radians(theta)) * math.sin(math.radians(theta_h)) *
                math.cos(math.radians(phi - phi_h)) +
                math.cos(math.radians(theta)) * math.cos(math.radians(theta_h))
            )
            ang_dist = math.degrees(math.acos(max(-1, min(1, cos_ang))))
            if ang_dist <= ang_radius:
                return False

        return True

def generate_random_holes(n_holes, detector_area, obstacle_radius):
    holes = []
    detector_ang_radius = math.degrees(math.asin(math.sqrt(detector_area) / obstacle_radius)) # Approximate detectors angular radius to control the size of the holes
    for _ in range(n_holes):
        z = random.uniform(-1.0, 1.0)
        theta = math.degrees(math.acos(z))  # Random on a sphere
        phi = random.uniform(0, 360)
        ang_radius = random.uniform(0.6, 1.0) * detector_ang_radius # Randomises hole areas within range
        holes.append((theta, phi, ang_radius))
    return holes

def min_separation(holes):
    min_sep = 2 * max(ang_radius for _, _, ang_radius in holes) # Minumum seperation between sampled detectors is twice the max radius of the holes to avoid detectors overlappong the same hole
    return min_sep

def fibonacci_sphere_points(radius, n_points): # Uniform detector placements around source
    points = []
    golden_ratio = (1 + 5**0.5) / 2
    for i in range(n_points):
        theta = math.acos(1 - 2*(i + 0.5)/n_points)
        phi = 2 * math.pi * i / golden_ratio
        points.append(Vector3d(
            radius * math.sin(theta) * math.cos(phi),
            radius * math.sin(theta) * math.sin(phi),
            radius * math.cos(theta)
        ))
    return points

def detector_angles(normal): # Get theta, phi angles of detector normal
    normal = normal.copy()
    normal.normalise()
    ref = Vector3d(0, 0, 1)
    theta = math.degrees(math.acos(max(-1, min(1, normal.dot(ref)))))
    phi = math.degrees(math.atan2(normal.y, normal.x))
    return theta, phi

def calculate_blocked_particles(obstacle, particles): # Filter out particles blocked by obstacle
    val_particles = []
    for p in particles:
        if obstacle.block_p(p):
            continue
        val_particles.append(p)
    return val_particles    

def calculate_efficiency(detector, val_particles, particles): # Monte Carlo efficiency estimate
    num_hit = 0
    for i in val_particles:
        if detector.is_hit(i):
            num_hit += 1
    ef = num_hit/len(particles)
    return ef

def top_10_efficiency(det_with_ef, min_separation): # Select top 10 spaced detectors
    detef_sorted = sorted(det_with_ef, key=lambda x: x[1], reverse=True)
    selected = []
    selected_pos = []
    for det, ef in detef_sorted:
        too_close = False
        for i in selected_pos:
            if det.position.angular_sep(i) < min_separation:
                too_close = True
                break
        if not too_close:
            selected.append((det, ef))
            selected_pos.append(det.position)
        if len(selected) >= 10:
            break
    return selected

def fine_point_scan(top_10, n_detectors, angular_scan_deg, val_particles, particles): # Refine detector normal
    angular_scan_rad = math.radians(angular_scan_deg / 2)
    best_dets = []
    for det, ef in top_10:
        normal = det.normal.copy()
        normal.normalise()
        best_ef = ef
        best_normal = normal.copy()

        # Tangent plane axes
        ref = Vector3d(0,0,1) if abs(normal.dot(Vector3d(0,0,1))) < 0.99 else Vector3d(0,1,0)
        u = normal.cross(ref)
        u.normalise()
        v = normal.cross(u)
        v.normalise()

        angles = [i * (angular_scan_rad / n_detectors) - angular_scan_rad/2 for i in range(n_detectors)]

        # Scan small rotations
        for u_rot in angles:
            test1_normal = Vector3d.rotate(normal, u, u_rot)
            for v_rot in angles:
                test_normal = Vector3d.rotate(test1_normal, v, v_rot)
                test_det = Detector(det.position.x, det.position.y, det.position.z,
                                    test_normal, det.area, det.shape)
                test_ef = calculate_efficiency(test_det, val_particles, particles)
                if test_ef > best_ef:
                    best_ef = test_ef
                    best_normal = test_normal.copy()

        optimized_det = Detector(det.position.x, det.position.y, det.position.z,
                                 best_normal, det.area, det.shape)
        best_dets.append((optimized_det, best_ef))

    return best_dets

def optimize_detector_orientations(args): # Parallel orientation optimization
    det, ef, val_particles, particles, n_orientations = args
    best_ef = ef
    best_normal = det.normal.copy()
    normals = fibonacci_sphere_points(1.0, n_orientations)
    for i in normals:
        temp_det = Detector(det.position.x, det.position.y, det.position.z, i, det.area, det.shape)
        temp_ef = calculate_efficiency(temp_det, val_particles, particles)
        if temp_ef > best_ef:
            best_ef = temp_ef
            best_normal = i
    opt_det = Detector(det.position.x, det.position.y, det.position.z, best_normal, det.area, det.shape)
    return (opt_det, best_ef)

def pp_orientation_optimization(selected, val_particles, particles, n_orientations): # Parallel dispatch
    args_list = [(det, ef, val_particles, particles, n_orientations) for det, ef in selected]
    with Pool(processes=cpu_count()) as pool:
        optimized = pool.map(optimize_detector_orientations, args_list)
    return optimized

def setup_experiment(num_particles): # Initialize particles, detectors, obstacle
    n_holes = 200
    source = Vector3d(0, 0, 0)
    radius_of_obstacle = 5
    radius = 10
    n_detectors = 1000
    detector_area = 1.0
    particles = [Particle(0,0,0) for _ in range(num_particles)]
    holes = generate_random_holes(n_holes, detector_area, radius_of_obstacle)
    obstacle = Obstacle(source, radius_of_obstacle, holes)
    positions = fibonacci_sphere_points(radius, n_detectors)
    detectors = []
    for i in positions:
        normal = i.copy()
        normal.normalise()
        detectors.append(Detector(i.x, i.y, i.z, normal, detector_area, "square"))
    return detectors, obstacle, holes, particles

def process_detector(args): # Batch efficiency calculation
    detectors, val_particles, particles = args
    results = []
    for det in detectors:
        ef = calculate_efficiency(det, val_particles, particles)
        results.append((det, ef))
    return results

def parallel_initial_scan(detectors, val_particles, particles): # Scan all detectors
    n_cores = cpu_count()
    chunk_size = max(1, len(detectors) // n_cores)
    detector_chunks = [(detectors[i:i + chunk_size], val_particles, particles)
                       for i in range(0, len(detectors), chunk_size)]
    with Pool(processes=n_cores) as pool:
        all_results = pool.map(process_detector, detector_chunks)
    det_with_ef = []
    for chunk_results in all_results:
        det_with_ef.extend(chunk_results)
    return det_with_ef

def fine_scan_single(args): # Single detector fine scan
    det, angular_scan_deg, val_particles, particles, n_angles, detector_area, shape = args
    angular_scan_rad = math.radians(angular_scan_deg / 2)
    normal = det.normal.copy()
    normal.normalise()
    best_ef = calculate_efficiency(det, val_particles, particles)
    best_normal = normal.copy()

    ref = Vector3d(0,0,1) if abs(normal.dot(Vector3d(0,0,1))) < 0.99 else Vector3d(0,1,0)
    u = normal.cross(ref)
    u.normalise()
    v = normal.cross(u)
    v.normalise()

    angles = [i * (angular_scan_rad / n_angles) - angular_scan_rad/2 for i in range(n_angles)]

    for u_rot in angles:
        test1_normal = Vector3d.rotate(normal, u, u_rot)
        for v_rot in angles:
            test_normal = Vector3d.rotate(test1_normal, v, v_rot)
            test_det = Detector(det.position.x, det.position.y, det.position.z,
                               test_normal, detector_area, shape)
            test_ef = calculate_efficiency(test_det, val_particles, particles)
            if test_ef > best_ef:
                best_ef, best_normal = test_ef, test_normal.copy()

    return Detector(det.position.x, det.position.y, det.position.z,
                   best_normal, detector_area, shape), best_ef

def parallel_fine_scan(top_detectors, angular_scan_deg, val_particles, particles, 
                       n_angles=15, detector_area=1.0, shape="square"): # Scan top detectors
    args_list = [(det, angular_scan_deg, val_particles, particles, n_angles, detector_area, shape)
                 for det, _ in top_detectors]
    with Pool(processes=min(cpu_count(), len(args_list))) as pool:
        results = pool.map(fine_scan_single, args_list)
    return results

def angular_optimization(shape_dets, val_particles, particles, n_orientations): # Wrapper for PP orientation
    return pp_orientation_optimization(shape_dets, val_particles, particles, n_orientations)

def optimize_rotation_single(args): # Rotation around normal for single detector
    det, val_particles, particles, n_rotations, detector_area, shape = args
    best_eff = calculate_efficiency(det, val_particles, particles)
    best_angle = 0
    for i in range(n_rotations):
        angle = 2 * math.pi * i / n_rotations
        rotated_normal = Vector3d.rotate(det.normal, det.normal, angle)
        test_det = Detector(det.position.x, det.position.y, det.position.z,
                          rotated_normal, detector_area, shape)
        test_eff = calculate_efficiency(test_det, val_particles, particles)
        if test_eff > best_eff:
            best_eff, best_angle = test_eff, angle
    rotated_normal = Vector3d.rotate(det.normal, det.normal, best_angle)
    return Detector(det.position.x, det.position.y, det.position.z,
                   rotated_normal, detector_area, shape), best_eff, best_angle

def parallel_rotation_optimization(detectors, val_particles, particles, 
                                   n_rotations=12, detector_area=1.0, shape="square"): # All detectors
    args_list = [(det, val_particles, particles, n_rotations, detector_area, shape) for det in detectors]
    with Pool(processes=min(cpu_count(), len(args_list))) as pool:
        results = pool.map(optimize_rotation_single, args_list)
    return results

def test_different_shapes_fair(original_top_10, val_particles, particles, n_orientations=50): 
    """Fair comparison of shapes starting from same orientation"""
    shapes = ["square", "circle", "hexagon"]
    results = {}
    # Accept triplets: (det, ef, rotation)
    top_positions = [det.position for det, _, _ in original_top_10]
    detector_area = original_top_10[0][0].area

    for shape in shapes:
        shape_dets = []
        for pos in top_positions:
            # All detectors start pointing at source
            initial_normal = Vector3d(-pos.x, -pos.y, -pos.z)
            initial_normal.normalise()
            new_det = Detector(pos.x, pos.y, pos.z, initial_normal, detector_area, shape)
            initial_eff = calculate_efficiency(new_det, val_particles, particles)
            shape_dets.append((new_det, initial_eff))
        optimized = angular_optimization(shape_dets, val_particles, particles, n_orientations)
        optimized.sort(key=lambda x: x[1], reverse=True)
        top_optimized = optimized[:10]
        total_eff = sum(ef for _, ef in top_optimized)
        avg_eff = total_eff / len(top_optimized)
        results[shape] = {'total': total_eff, 'average': avg_eff, 'detectors': top_optimized}
    return results


def parallel_shape_comparison(top_positions, shapes, val_particles, particles, n_orientations=50):
    """Compare different shapes starting from same positions in parallel"""
    detector_area = 1.0
    results = {}

    for shape in shapes:
        shape_dets = []
        for pos in top_positions:
            # Start detector pointing at source
            initial_normal = Vector3d(-pos.x, -pos.y, -pos.z)
            initial_normal.normalise()
            det = Detector(pos.x, pos.y, pos.z, initial_normal, detector_area, shape)
            ef = calculate_efficiency(det, val_particles, particles)
            shape_dets.append((det, ef))
        # Optimize orientations in parallel
        optimized = angular_optimization(shape_dets, val_particles, particles, n_orientations)
        optimized.sort(key=lambda x: x[1], reverse=True)
        top_optimized = optimized[:10]  # Take top 10 for fair comparison
        total_eff = sum(ef for _, ef in top_optimized)
        avg_eff = total_eff / len(top_optimized)
        results[shape] = {'total': total_eff, 'average': avg_eff, 'detectors': top_optimized}

    return results
    
def main():  # Full simulation workflow with top 10 grid output
    import time
    total_start_time = time.time()

    num_particles = 1000
    detectors, obstacle, holes, particles = setup_experiment(num_particles)
    val_particles = calculate_blocked_particles(obstacle, particles)
    min_sep = min_separation(holes)

    print("="*80)
    print("PARTICLE DETECTOR OPTIMIZATION SIMULATION")
    print("="*80)
    print(f"Setup complete: {len(particles)} particles, {len(val_particles)} unblocked")
    print(f"{len(holes)} holes, {len(detectors)} detectors, min separation {min_sep:.2f}°")
    print(f"Using {cpu_count()} CPU cores")

    # Parallel initial scan
    det_with_ef = parallel_initial_scan(detectors, val_particles, particles)
    top_10 = top_10_efficiency(det_with_ef, min_sep)

    # Fine scan
    fine_scanned = parallel_fine_scan(top_10, 5.0, val_particles, particles, n_angles=10)

    # Rotation optimization
    detectors_after_fine = [det for det, _ in fine_scanned]
    rotation_results = parallel_rotation_optimization(detectors_after_fine, val_particles, particles, n_rotations=12)
    rotation_optimized = [(det, ef, angle) for det, ef, angle in rotation_results]

    # Print top 10 detectors
    print("\nTop 10 Detectors (Position, Orientation, Rotation, Efficiency):")
    print("-"*80)
    print(f"{'Index':<5} | {'Position (x,y,z)':<30} | {'Normal (x,y,z)':<30} | {'Rotation':<8} | {'Eff':<6}")
    print("-"*80)
    for idx, (det, ef, rot) in enumerate(rotation_optimized[:10], 1):
        pos = det.position
        norm = det.normal
        print(f"{idx:<5} | ({pos.x:.3f},{pos.y:.3f},{pos.z:.3f})   | ({norm.x:.3f},{norm.y:.3f},{norm.z:.3f})   | {rot:.2f}   | {ef:.6f}")
    print("-"*80)

    # Shape comparison
    top_positions = [det.position for det, ef, _ in rotation_optimized[:10]]
    shape_results = test_different_shapes_fair(rotation_optimized[:10], val_particles, particles, n_orientations=30)

    # Print shape comparison table
    print("\nShape Efficiency Comparison (Total and Average):")
    print("="*50)
    print(f"{'Shape':<10} | {'Total Efficiency':<16} | {'Average Efficiency':<16}")
    print("-"*50)
    for shape, data in shape_results.items():
        total = data['total']
        avg = data['average']
        print(f"{shape:<10} | {total:<16.6f} | {avg:<16.6f}")
    print("="*50 + "\n")

    total_simulation_time = time.time() - total_start_time
    print(f"Simulation completed in {total_simulation_time:.2f} seconds")

    return {
        'initial_scan': det_with_ef,
        'top_10_initial': top_10,
        'fine_scanned': fine_scanned,
        'rotation_optimized': rotation_optimized,
        'shape_results': shape_results,
        'performance': {'total_time': total_simulation_time}
    }

if __name__ == "__main__":
    results = main()

