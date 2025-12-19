import re
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def ensure_dirs():
    root = Path(__file__).resolve().parents[2]
    data_dir = root / "data"
    images_dir = Path(__file__).resolve().parent / "imagens"
    
    data_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    
    return root, data_dir, images_dir


def cities_xlsx_path(data_dir: Path) -> Path:
    path = data_dir / "cidades_regioes.xlsx"
    if not path.exists():
        raise FileNotFoundError("Arquivo cidades_regioes.xlsx não encontrado em data.")
    return path


def pick_dataset(data_dir: Path) -> Path:
    files = [p for p in data_dir.glob("*.xlsx") if p.name.lower() != "cidades_regioes.xlsx"]
    if not files:
        raise FileNotFoundError("Nenhum arquivo de dados .xlsx encontrado em data.")
    return files[0]


def load_data(dataset_path: Path, cities_xlsx: Path):
    df = pd.read_excel(dataset_path)
    city_map_df = pd.read_excel(cities_xlsx)
    cidade_regiao = dict((str(r["Cidade"]).strip().lower(), int(r["Regiao"])) for _, r in city_map_df.iterrows())
    return df, cidade_regiao


def normalize_categorical(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    # Normalize negatives to "Não possui"
    # "vazias", "none", "Não" -> "Não possui"
    s_lower = s.str.lower()
    mask_negative = s.isna() | (s == "") | s_lower.isin(["nan", "none", "não", "nao"])
    s[mask_negative] = "Não possui"
    return s


def split_and_clean(series: pd.Series) -> pd.Series:
    """
    Splits strings by comma, strips whitespace.
    """
    # 1. Split by comma
    s = series.astype(str).str.split(',')
    
    # 2. Explode to get individual items
    items = s.explode()
    
    # 3. Strip whitespace
    items = items.str.strip()
    
    # 4. Remove empty strings (but keep "Não possui" if it was set before)
    items = items[items != ""]
    
    return items


def plot_pie(ax, counts):
    if len(counts) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.axis('off')
        return

    labels = counts.index
    values = counts.values
    
    # Colormap
    cmap = plt.get_cmap("Set3")
    colors = [cmap(i % 12) for i in range(len(values))]
    
    # Plot
    # We remove autopct here and add annotations manually below
    wedges, texts = ax.pie(
        values, 
        labels=None, 
        startangle=90,
        colors=colors,
        wedgeprops=dict(width=0.4, edgecolor='white')
    )

    # Annotation logic for labels
    # Threshold for "small" slice: 5%
    threshold = 5.0
    total = sum(values)

    outside_labels = []

    for i, w in enumerate(wedges):
        pct = (values[i] / total) * 100
        
        # Angle of the wedge center
        ang = (w.theta2 - w.theta1) / 2. + w.theta1
        
        # Coordinates on the unit circle (wedge radius is 1)
        y = np.sin(np.deg2rad(ang))
        x = np.cos(np.deg2rad(ang))
        
        if pct >= threshold:
            # Inside label
            r_text = 0.8
            ax.text(x*r_text, y*r_text, f"{pct:.1f}%", ha='center', va='center', fontweight='bold', color='black')
        else:
            # Collect for outside processing
            outside_labels.append({
                'pct': pct,
                'x': x,
                'y': y,
                'ang': ang,
                'side': 1 if x >= 0 else -1
            })
    
    # Process collisions for outside labels
    # Separate left and right
    left_labels = [l for l in outside_labels if l['side'] == -1]
    right_labels = [l for l in outside_labels if l['side'] == 1]
    
    min_dist = 0.15
    
    def resolve_overlaps(labels):
        if not labels:
            return
        # Sort by Y descending (Top -> Bottom)
        labels.sort(key=lambda z: z['y'], reverse=True)
        
        # Assign initial target Ys
        targets = [l['y'] for l in labels]
        
        # 1. Pass Top->Bottom to push down overlaps
        for i in range(1, len(targets)):
            dist = targets[i-1] - targets[i]
            if dist < min_dist:
                targets[i] = targets[i-1] - min_dist
                
        # Update labels
        for i, l in enumerate(labels):
            l['y_target'] = targets[i]
            
    resolve_overlaps(left_labels)
    resolve_overlaps(right_labels)
    
    # Draw outside labels
    for l in outside_labels:
        # Defaults
        x_text_target = 1.35 * l['side']
        # If y_target wasn't set (e.g. logic error), fallback to y
        y_text_target = l.get('y_target', l['y'])
        
        connectionstyle = f"angle,angleA=0,angleB={l['ang']}"
        alignment = "left" if l['side'] == 1 else "right"
        
        ax.annotate(
             f"{l['pct']:.1f}%", 
             xy=(l['x'], l['y']), 
             xytext=(x_text_target, y_text_target),
             horizontalalignment=alignment,
             verticalalignment="center",
             arrowprops=dict(arrowstyle="-", connectionstyle=connectionstyle, color='black')
        )
    
    # Legend
    # Wrap legend labels
    labels_wrapped = [textwrap.fill(str(l), 30) for l in labels]
    
    ax.legend(
        wedges, 
        labels_wrapped, 
        title="Categorias",
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )


def run():
    print("Iniciando geração do Gráfico 21...")
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    try:
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    # Indices (0-based)
    # Col G = 6 (Cidade)
    # Col FQ = 172
    
    idx_cidade = 6
    idx_fq = 172
    
    # Safety check
    if df.shape[1] <= idx_fq:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {idx_fq}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_fq = df.columns[idx_fq]

    # Map regions
    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        
        # 1. Normalize negatives first
        # "O sistema deve identificar todas as variações de resposta negativa: células vazias, células com texto 'none' ou 'Não'.
        # Todas essas variações devem ser convertidas para uma categoria única: 'Não possui'."
        
        # We work on a copy to avoid SettingWithCopy warning on the original df slice if possible, 
        # though split_and_clean creates new series anyway.
        
        raw_series = dados_regiao[col_fq].copy()
        
        # Helper to normalize "negatives" to "Não possui" before splitting?
        # Actually, if we split first, "Não, algo" becomes "Não" and "algo". 
        # But "Não" usually stands alone or implies negative. 
        # The instruction says: "Normaliza ('none'/vazio = 'Não possui') -> Aplica Split nos demais".
        # So we should normalize the "whole cell" first if it matches negative patterns.
        
        # Let's normalize the raw series first.
        s_normalized = normalize_categorical(raw_series)
        
        # Now split. "Não possui" will remain "Não possui" (no commas).
        # "SIM, SIE" will become "SIM" and "SIE".
        s_split = split_and_clean(s_normalized)
        
        # Rename "other" to "Outros" if present
        s_split = s_split.replace(to_replace=r'(?i)^other$', value='Outros', regex=True)
        
        counts = s_split.value_counts()
        
        # --- PLOTTING ---
        
        fig, ax = plt.subplots(figsize=(10, 7), constrained_layout=True)
        
        # Title centered on the figure, not the axes
        fig.suptitle(f"Registros Sanitários - Região {regiao_label}", fontsize=18, weight='bold', x=0.5)
        
        plot_pie(ax, counts)
        
        # Footer: Cities
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            # Add footer text
            fig.text(0.5, 0.02, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10, wrap=True)
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        # Removed bbox_inches='tight' to ensure title centering on the full image width
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
