from ase.io import read, write

# 获取用户输入的间隔帧数
interval = int(input("请输入间隔帧数："))

# 读取XDATCAR文件，每隔100帧取一帧
atoms_list = read('XDATCAR', index=f'::{interval}')

# 将每一帧保存为单独的POSCAR文件
for i, atoms in enumerate(atoms_list):
    write(f'POSCAR_{i}', atoms, format='vasp')