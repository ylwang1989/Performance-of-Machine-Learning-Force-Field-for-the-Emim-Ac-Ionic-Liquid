import os, sys
import numpy as np
from ase.io import read, write
from ase.io.extxyz import write_extxyz
from io import StringIO
from tqdm import tqdm


def Convert_atoms(atom):
    # 1 eV/Å^3 = 160.21766 GPa
    xx, yy, zz, yz, xz, xy = -atom.calc.results['stress'] * atom.get_volume()  # *160.21766
    atom.info['virial'] = np.array([(xx, xy, xz), (xy, yy, yz), (xz, yz, zz)])
    atom.calc.results['energy'] = atom.calc.results['free_energy']
    del atom.calc.results['stress']
    del atom.calc.results['free_energy']


def find_vasprun(start_path='.'):
    result = []
    for root, dirs, files in os.walk(start_path):
        if 'vasprun.xml' in files:
            result.append(os.path.join(root, 'vasprun.xml'))
    return result


def write_with_config(filename, atoms_list, config_type):
    """调用 ASE 写一帧，然后修改第二行，添加 Config_type"""
    with open(filename, "a") as f:
        for atoms in atoms_list:
            # 用 ASE 把一帧写到字符串
            buf = StringIO()
            write_extxyz(buf, [atoms])
            lines = buf.getvalue().splitlines()

            # 第二行加 Config_type
            if len(lines) > 1:
                lines[1] = lines[1] + f' Config_type="{config_type}"'

            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    file_list = find_vasprun(start_path=sys.argv[1])

    cnum = 0     # total number of configuration
    err_list = []
    out_file = "train.xyz"
    # 先清空
    open(out_file, "w").close()

    for dir_name in tqdm(file_list):
        try:
            frames = read(dir_name.strip("\n"), index=":")   # 这里改成 frames 表示一堆帧
        except Exception as e:
            err_list.append(dir_name)
            continue

        # 获取上一级和当前文件夹名
        cur_dir = os.path.basename(os.path.dirname(dir_name))       
        parent_dir = os.path.basename(os.path.dirname(os.path.dirname(dir_name)))  
        config_type = f"{parent_dir}-{cur_dir}"

        # 转换+写出
        for frame in frames:
            Convert_atoms(frame)
        write_with_config(out_file, frames, config_type)   # 把 frames 传进去

        cnum += len(frames)

    print(f"The total number of configurations is: {cnum}\n")

    if err_list:
        print("The list of failed calculation files is as follows.")
        for err_dirname in err_list:
            print(err_dirname)
    else:
        print("All calculations are successful!")
