import os
import time
import random
import math
from typing import List, Tuple, Dict, Set, Any

import random_map

# ==========================================
# 1. ENVIRONMENT MODULE (ระบบจำลองสภาพแวดล้อม)
# ==========================================
class DroneEnvironment:
    def __init__(self, seed: int = None):
        """
        ระบบรับโหลดโครงสร้างแผนที่มาจากโมดูล crazy_map เพื่อความท้าทายขั้นสุด
        """
        # เรียกใช้งานฟังก์ชันเจนแผนที่เขาวงกตจาก crazy_map.py
        self.grid, self.start, self.goal, self.size = random_map.generate_random_map(seed)

    def get_percepts(self, current_pos: Tuple[int, int]) -> Dict[str, Any]:
        """ [Percepts Function] คืนค่าสิ่งที่โดรนรับรู้ ณ ตำแหน่งปัจจุบัน """
        r, c = current_pos
        percepts = {
            "current_position": current_pos,
            "goal_position": self.goal,
            "dimensions": (self.size, self.size),
            "available_actions": [] 
        }
        
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] # บน, ล่าง, ซ้าย, ขวา
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < self.size and 0 <= nc < self.size:
                cell_type = self.grid[nr][nc]
                if cell_type != 1: 
                    cost = 1 if cell_type == 0 else 5 # ช่องสีเขียว cost=1, ช่องสีขาว(มีลมแรง) cost=5
                    percepts["available_actions"].append(((nr, nc), cost))
                    
        return percepts

# ==========================================
# 2. VISUALIZATION MODULE (แสดงผลแอนิเมชันและสถิติเปรียบเทียบ)
# ==========================================
def render_map(env: DroneEnvironment, path: List[Tuple[int, int]] = [], current_drone: Tuple[int, int] = None):
    """ วาดแผนที่พื้นฐานบนหน้าจอ Terminal """
  
    symbols = {0: "🟩", 1: "🧱", 2: "💨"}
    path_set = set(path)
    
    print(f" 🚁 [Smart Drone Simulation] Map Size: {env.size}x{env.size}")
    print("=" * (env.size * 3))
    
    for r in range(env.size):
        row_str = ""
        for c in range(env.size):
            pos = (r, c)
            if pos == current_drone:
                row_str += "🛸" 
            elif pos == env.start:
                row_str += "🚩" 
            elif pos == env.goal:
                row_str += "🎯" 
            elif pos in path_set:
                row_str += "🔵" 
            else:
                row_str += symbols[env.grid[r][c]]
        print(row_str)

def get_path_stats(env: DroneEnvironment, path: List[Tuple[int, int]]) -> Dict[str, Any]:
    """ ฟังก์ชันช่วยคำนวณรายละเอียดสถิติเชิงลึกของเส้นทาง """
    if not path:
        return {"steps": "N/A", "cost": "inf", "normal": "N/A", "wind": "N/A", "avg": "N/A"}
    
    cost = 0
    normal_count = 0
    wind_count = 0
    for t in range(1, len(path)):
        cell_type = env.grid[path[t][0]][path[t][1]]
        if cell_type == 2:
            cost += 5
            wind_count += 1
        else:
            cost += 1
            normal_count += 1
            
    avg_cost = cost / (len(path) - 1) if len(path) > 1 else 0
    return {
        "steps": len(path) - 1,
        "cost": cost,
        "normal": normal_count,
        "wind": wind_count,
        "avg": f"{avg_cost:.2f}"
    }

def animate_path(env: DroneEnvironment, report_data: Dict[str, Any], chosen_algo: str, delay: float = 0.3):
    """
    เล่นแอนิเมชันการบินของโดรนทีละ Time Step (เน้นเฉพาะแผนที่)
    และทำการสรุปข้อมูล Metrics เปรียบเทียบทั้ง 2 วิธีตอนจบภารกิจเท่านั้น
    """
    path = report_data[chosen_algo][0]
    if not path:
        print(f"❌ ไม่พบเส้นทางในการเดินทางสำหรับ {chosen_algo}")
        return
        
    for t, node in enumerate(path):
        render_map(env, path[:t], current_drone=node)
        print("=" * (env.size * 3))
        print(f"⏱️  [REPLAYING: {chosen_algo.upper()}]  Time Step: {t} / {len(path)-1}")
        print("=" * (env.size * 3))
        time.sleep(delay)
        
    render_map(env, path, current_drone=env.goal)
    
    blind_stats = get_path_stats(env, report_data['Blind Search'][0])
    heur_stats = get_path_stats(env, report_data['Heuristic Search (A*)'][0])
    
    print("=" * (env.size * 3))
    print(f"🎉 ภารกิจสำเร็จ! โดรนจำลองวิธี [{chosen_algo}] บินถึงโรงพยาบาลเป้าหมายแล้ว")
    print("=" * (env.size * 3))
    print("📊 FINAL MISSION STATISTICS COMPARISON REPORT")
    print("-" * (env.size * 3 + 20))
    print(f"{'Mission Metrics':<28} | {'Blind Search':<15} | {'Heuristic (A*)':<15}")
    print("-" * (env.size * 3 + 20))
    print(f"{'Total Time Steps (จำนวนก้าว)':<28} | {str(blind_stats['steps']):<15} | {str(heur_stats['steps']):<15}")
    print(f"{'Total Energy Used (พลังงานสุทธิ)':<28} | {str(blind_stats['cost']):<15} | {str(heur_stats['cost']):<15}")
    print(f"{'🟩 Normal Tiles Visited':<28} | {str(blind_stats['normal']):<15} | {str(heur_stats['normal']):<15}")
    print(f"{'💨 Wind Zones Navigated':<28} | {str(blind_stats['wind']):<15} | {str(heur_stats['wind']):<15}")
    print(f"{'⚡ Average Cost per Step':<28} | {str(blind_stats['avg']):<15} | {str(heur_stats['avg']):<15}")
    print("-" * (env.size * 3 + 20))
    print(f"{'Nodes Expanded (จำนวนโหนดที่ค้น)':<28} | {str(report_data['Blind Search'][2]):<15} | {str(report_data['Heuristic Search (A*)'][2]):<15}")
    print(f"{'Execution Time (เวลาประมวลผล)':<28} | {report_data['Blind Search'][3]:<15.2f} | {report_data['Heuristic Search (A*)'][3]:<15.2f}")
    print("=" * (env.size * 3 + 20))

# ==========================================
# 3. STUDENT MODULE CODE 
# (เฉพาะโค้ดใน class StudentSolver เท่านั้น ที่จะถูกนำไปตรวจ
#  ดังนั้น ห้ามเพิ่ม dependency จากภายใน class นี้ ออกไปภายนอกเด็ดขาด)
# ==========================================
class StudentSolver:
    # Blind Search
    def blind_search(env: DroneEnvironment) -> Tuple[List[Tuple[int, int]], int]:
        start = env.start
        goal = env.goal
        path = [start]
        nodes_expanded = 0
        current = start
        while current != goal and nodes_expanded < 1000:
            nodes_expanded += 1
            percepts = env.get_percepts(current)
            actions = percepts["available_actions"]
            if not actions: break
            current = random.choice(actions)[0]  # ตัวอย่างนี้ใช้ Random search
            path.append(current)
        return path if path[-1] == goal else [], nodes_expanded

    #Heuristic Search (โค้ดในฟังก์ชันนี้ ยังไม่สมบูรณ์หลายจุด รอให้นศ.เติมเต็มพร้อมกับ heuristic function)
    #หมายเหตุ: นศ.ควรศึกษาการทำงานของ heapq ให้เข้าใจถ่องแท้ ก่อนแก้ไขฟังก์ชันนี้
    def heuristic_search(env: DroneEnvironment) -> Tuple[List[Tuple[int, int]], int]:
        import heapq
        start = env.start
        goal = env.goal
        
        def heuristic(p1, p2): # Implement your heuristic function here.
            return random.randint(0, 24) # ขณะนี้เป็น random 
            # หากต้องการทดลองใช้ Euclidean distance ให้เปลี่ยนเป็น return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])
        
        # queue เป็น list ที่ประกอบไปด้วย [f, g, current_position, solution_path]
        # โดยที่ f(total cost) = g(actual cost) + h(heuristic cost)
        queue = [(0 + heuristic(start, goal), 0, start, [start])] 
        visited = set()
        nodes_expanded = 0
        
        while queue:
            f, g, current, path = heapq.heappop(queue)
            # ตรงนี้ยังไม่ได้เช็คว่า ถ้า current เคยไปแล้ว ไม่ควรไปอีก
            visited.add(current)
            nodes_expanded += 1
            
            if current == goal:
                return path, nodes_expanded
                
            percepts = env.get_percepts(current)
            for next_pos, cost in percepts["available_actions"]:
                # ควรทำอะไรบางอย่างกับ next_pos และ cost
                f = heuristic(next_pos, goal) #บรรทัดนี้ควรแก้ไข
                heapq.heappush(queue, (f, g, next_pos, path + [next_pos])) #บรรทัดนี้ควรแก้ไข 
                    
        return [], nodes_expanded

# ==========================================
# 4. EVALUATION MODULE 
# ==========================================
def calculate_path_cost(env: DroneEnvironment, path: List[Tuple[int, int]]) -> int:
    if not path or path[0] != env.start or path[-1] != env.goal:
        return float('inf')
    cost = 0
    for i in range(len(path) - 1):
        r, c = path[i+1]
        cost += 5 if env.grid[r][c] == 2 else 1
    return cost

def run_evaluation():
    map_seed = random.randint(1, 10000)
    env = DroneEnvironment(seed=map_seed)
    results = {}
    
    # 1. Blind Search
    start_time = time.perf_counter()
    blind_path, blind_nodes = StudentSolver.blind_search(env)
    blind_time = (time.perf_counter() - start_time) * 1000 
    blind_cost = calculate_path_cost(env, blind_path)
    results['Blind Search'] = (blind_path, blind_cost, blind_nodes, blind_time)
    
    # 2. Heuristic Search (A*)
    start_time = time.perf_counter()
    heuristic_path, heuristic_nodes = StudentSolver.heuristic_search(env)
    heuristic_time = (time.perf_counter() - start_time) * 1000 
    heuristic_cost = calculate_path_cost(env, heuristic_path)
    results['Heuristic Search (A*)'] = (heuristic_path, heuristic_cost, heuristic_nodes, heuristic_time)
    
    print("\n" + "="*50)
    print(f"📊 EVALUATION METRICS REPORT")
    print("="*50)
    print(f"{'Metrics':<25} | {'Blind Search':<15} | {'Heuristic (A*)':<15}")
    print("-" * 62)
    print(f"{'Path Cost (พลังงานที่ใช้)':<25} | {str(blind_cost):<15} | {str(heuristic_cost):<15}")
    print(f"{'Nodes Expanded (โหนดที่ค้น)':<25} | {str(blind_nodes):<15} | {str(heuristic_nodes):<15}")
    print(f"{'Search Time (ms)':<25} | {blind_time:<15.2f} | {heuristic_time:<15.2f}")
   
    print("="*50)
    
    return env, results

# ==========================================
# MAIN EXECUTION
# ==========================================
if __name__ == "__main__": 
    env, report = run_evaluation()
    
# อัลกอริทึม Blind Search
    chosen_algo = 'Blind Search'
    input("\nกด Enter เพื่อเริ่มเล่น Simulation Blind-Search Drone...")
    if chosen_algo in report and report[chosen_algo][0]:
        time_step_delay = 0.1
        animate_path(env, report, chosen_algo=chosen_algo, delay=time_step_delay)
    else:
        print(f"\n❌ [Blind Search ขอยอมแพ้] ไม่สามารถหาเส้นทางในเขาวงกต crazy_map นี้ได้ใน 1,000 ก้าว")

# อัลกอริทึม Heuristic Search (A*)
    chosen_algo = 'Heuristic Search (A*)'
    input("\nกด Enter เพื่อเริ่มเล่น Simulation Heuristic Drone...")
    if chosen_algo in report and report[chosen_algo][0]:
        time_step_delay = 0.1 # แผนที่ใหญ่ขึ้น ปรับ delay เร็วขึ้นนิดนึง
        animate_path(env, report, chosen_algo=chosen_algo, delay=time_step_delay)
    else:
        print(f"❌ [Heuristic Search ขอยอมแพ้] ไม่สามารถเล่นแอนิเมชันของ {chosen_algo} ได้เนื่องจากหาเส้นทางไม่สำเร็จ")
        render_map(env)