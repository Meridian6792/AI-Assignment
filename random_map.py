# random_map.py
import random
from typing import List, Tuple

def generate_random_map(seed: int = None) -> Tuple[List[List[int]], Tuple[int, int], Tuple[int, int], int]:
    """
    โมดูลสร้างแผนที่แบบสุ่มมาตรฐาน (Standard Random Map) สำหรับให้นักศึกษาทดสอบโปรแกรม
    0 = ทางโล่ง [🟩], 1 = ตึก/เขตห้ามบิน [🧱], 2 = โซนลมแรง [💨]
    """
    if seed is not None:
        random.seed(seed)
        
    configs = {"size": 15, "obstacle_prob": 0.15, "wind_prob": 0.10}

    size = configs["size"]
    
    # เริ่มต้นด้วยพื้นที่โล่งทั้งหมด
    grid = [[0 for _ in range(size)] for _ in range(size)]
    
    # สุ่มพิกัดจุดเริ่มต้น (🔔)
    start = (random.randint(0, size - 1), random.randint(0, size - 1))
    
    # สุ่มพิกัดจุดหมาย (🏥) โดยตรวจสอบไม่ให้ทับกับจุดเริ่มต้น
    while True:
        goal = (random.randint(0, size - 1), random.randint(0, size - 1))
        if goal != start:
            break
            
    # กระจายสิ่งกีดขวางและลมแรงแบบสุ่มตามความน่าจะเป็น
    for r in range(size):
        for c in range(size):
            if (r, c) == start or (r, c) == goal:
                continue
            
            rand = random.random()
            if rand < configs["obstacle_prob"]:
                grid[r][c] = 1 
            elif rand < (configs["obstacle_prob"] + configs["wind_prob"]):
                grid[r][c] = 2 
                
    return grid, start, goal, size