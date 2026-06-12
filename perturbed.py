import os
import sys
from pathlib import Path
import dpdata
from tqdm import tqdm

# 从命令行获取输入文件路径和微扰结构数量
structure_path = Path(sys.argv[1])
num = int(sys.argv[2])

# 创建存放生成POSCAR文件的目标文件夹
output_folder = structure_path.parent / f"{structure_path.stem}_perturb"
os.makedirs(output_folder, exist_ok=True)

# 使用 Path.glob 递归查找所有POSCAR文件
file_paths = list(structure_path.glob("**/POSCAR"))

# 检查是否找到 POSCAR 文件
if not file_paths:
    print("No POSCAR files found.")
    sys.exit(1)

# 遍历找到的 POSCAR 文件，并对其生成微扰结构
for i, file_path in enumerate(tqdm(file_paths, desc="Processing POSCAR files")):
    # 加载POSCAR文件，指定格式为VASP
    original_system = dpdata.System(file_path, format="vasp/poscar")
    
    # 生成微扰结构
    perturbed_system = original_system.perturb(
        pert_num=num,  # 使用命令行传入的 num 参数来定义微扰次数
        cell_pert_fraction=0.05,
        atom_pert_distance=0.05,
        atom_pert_style="uniform",
    )

    # 构造 task 文件夹路径并创建
    task_folder = output_folder / f"task.{i:03}"
    os.makedirs(task_folder, exist_ok=True)

    # 构造微扰后的POSCAR文件路径
    perturbed_file_path = task_folder / "POSCAR"

    # 将微扰后的POSCAR文件写入新文件中
    perturbed_system.to(fmt="vasp/poscar", sort=True, file_name=str(perturbed_file_path))
