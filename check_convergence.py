"""
Check whether SCF has reached convergence
"""

import os

# 定义要检查的文件路径
files_dir = './'

def check_convergence():
    for root, dirs, files in os.walk(files_dir):
        for file in files:
            if file.startswith('OUTCAR'):
                file_path = os.path.join(root, file)
                with open(file_path, 'r') as f:
                    lines = f.readlines()
                    if not any('energy  without entropy' in line for line in lines):
                        print(f"{file_path}: Not Converged")
                    #else:
                        #print(f"{file_path}: Converged")

if __name__ == "__main__":
    check_convergence()
