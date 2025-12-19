from pathlib import Path
import sys
import subprocess

def list_algorithms(root):
    base = root / "graficos"
    folders = []
    if base.exists():
        for p in base.iterdir():
            if p.is_dir() and (p / "main.py").exists():
                folders.append(p)
    return folders

def choose(folders):
    print("Selecione um gráfico:")
    for i, p in enumerate(folders):
        print(f"{i} - {p.name}")
    while True:
        sel = input("Digite o número: ").strip()
        if sel.isdigit():
            idx = int(sel)
            if 0 <= idx < len(folders):
                return folders[idx]
        print("Entrada inválida.")

def run_folder(folder):
    script = folder / "main.py"
    subprocess.run([sys.executable, str(script)], check=True)

def main():
    root = Path(__file__).resolve().parent
    folders = list_algorithms(root)
    if not folders:
        print("Nenhum algoritmo encontrado.")
        return
    if len(folders) == 1:
        run_folder(folders[0])
        return
    folder = choose(folders)
    run_folder(folder)

if __name__ == "__main__":
    main()