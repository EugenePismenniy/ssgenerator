import os, shutil

def clear_dir(path_to_dir):

    if not os.path.exists(path_to_dir):
        return

    if not os.path.isdir(path_to_dir):
        raise Exception(f"Can't clean! It is not a folder: {path_to_dir}")

    for f in os.listdir(path_to_dir):

        f2 = os.path.join(path_to_dir, f)
        
        if os.path.isfile(f2):
            os.remove(f2)
        elif os.path.isdir(f2):
            shutil.rmtree(f2)


def recursive_copy_dir_files(source, target):

    if not os.path.exists(target):
        os.mkdir(target)

    for f in os.listdir(source):

        f1 = os.path.join(source, f)
        f2 = os.path.join(target, f)

        if os.path.isfile(f1):
            shutil.copy(f1, f2)
        elif os.path.isdir(f1):
            recursive_copy_dir_files(f1, f2)


def replace_files(source, target):

    clear_dir(target)
    recursive_copy_dir_files(source, target)


            
