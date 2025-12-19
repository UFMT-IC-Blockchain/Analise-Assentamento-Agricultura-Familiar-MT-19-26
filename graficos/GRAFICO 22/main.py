import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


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


def clean_float(val):
    """
    Converts string with comma to float.
    Returns float or NaN.
    """
    if pd.isna(val) or val == "":
        return np.nan
    
    s = str(val).strip()
    if not s:
        return np.nan
        
    # Replace comma with dot
    s = s.replace(',', '.')
    
    try:
        return float(s)
    except ValueError:
        return np.nan


def plot_pie_subplot(ax, counts, title, unit_suffix=""):
    """
    Plots a pie chart on the given axes 'ax'.
    'counts' is a Series where index = label (production value) and value = frequency.
    """
    if len(counts) == 0:
        ax.text(0.5, 0.5, f"Sem dados de {title}", ha='center', va='center')
        ax.set_title(title, fontsize=14, weight='bold')
        ax.axis('off')
        return

    labels = counts.index
    values = counts.values
    total = sum(values)
    
    # Colormap
    cmap = plt.get_cmap("Set3")
    colors = [cmap(i % 12) for i in range(len(values))]
    
    # Plot Pie
    wedges, texts = ax.pie(
        values, 
        labels=None, 
        startangle=90,
        colors=colors,
        wedgeprops=dict(width=0.4, edgecolor='white')
    )
    
    ax.set_title(title, fontsize=14, weight='bold')

    # Annotation logic (Outside Labels)
    threshold = 5.0 # Inside label threshold
    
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
            ax.text(x*r_text, y*r_text, f"{int(values[i])}", ha='center', va='center', fontweight='bold', color='black')
        else:
            outside_labels.append({
                'text': f"{int(values[i])}", # Show count
                'x': x,
                'y': y,
                'ang': ang,
                'side': 1 if x >= 0 else -1
            })
    
    # Resolve overlaps for outside labels
    left_labels = [l for l in outside_labels if l['side'] == -1]
    right_labels = [l for l in outside_labels if l['side'] == 1]
    
    min_dist = 0.15
    
    def resolve_overlaps(lbls):
        if not lbls: return
        lbls.sort(key=lambda z: z['y'], reverse=True)
        targets = [l['y'] for l in lbls]
        for i in range(1, len(targets)):
            dist = targets[i-1] - targets[i]
            if dist < min_dist:
                targets[i] = targets[i-1] - min_dist
        for i, l in enumerate(lbls):
            l['y_target'] = targets[i]
            
    resolve_overlaps(left_labels)
    resolve_overlaps(right_labels)
    
    for l in outside_labels:
        x_text_target = 1.35 * l['side']
        y_text_target = l.get('y_target', l['y'])
        connectionstyle = f"angle,angleA=0,angleB={l['ang']}"
        alignment = "left" if l['side'] == 1 else "right"
        
        ax.annotate(
             l['text'], 
             xy=(l['x'], l['y']), 
             xytext=(x_text_target, y_text_target),
             horizontalalignment=alignment,
             verticalalignment="center",
             arrowprops=dict(arrowstyle="-", connectionstyle=connectionstyle, color='black')
        )
    
    # Legend: The categories are the Production Values (e.g., 200, 50)
    # Sort legend labels naturally
    # labels are floats or ints.
    
    # Format labels for legend
    legend_labels = []
    for val in labels:
        val_str = f"{int(val)}" if (isinstance(val, float) and val.is_integer()) else f"{val}"
        legend_labels.append(f"{val_str}{unit_suffix}")
            
    # Wrap legend if needed? Numbers are short.
    
    ax.legend(
        wedges, 
        legend_labels, 
        title="Volume",
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    ) 


def run():
    print("Iniciando geração do Gráfico 22...")
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    try:
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_unidade = 174  # FS
    idx_valor = 175    # FT
    
    if df.shape[1] <= idx_valor:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {idx_valor}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_unidade = df.columns[idx_unidade]
    col_valor = df.columns[idx_valor]

    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        work_df = dados_regiao[[col_unidade, col_valor, col_cidade]].copy()
        
        # Clean values
        work_df['valor_clean'] = work_df[col_valor].apply(clean_float)
        work_df = work_df.dropna(subset=['valor_clean'])
        
        # NOTE: Even if work_df is empty, we continue to generate the image (with empty charts)
        # as requested.
        
        if not work_df.empty:
            work_df['unidade_raw'] = work_df[col_unidade].astype(str).str.strip()
            work_df['unidade_lower'] = work_df['unidade_raw'].str.lower()
            
            # Use contains to catch "Kg, Unidade" or "Litro, Kg"
            df_kg = work_df[work_df['unidade_lower'].str.contains('kg', na=False)].copy()
            df_litro = work_df[work_df['unidade_lower'].str.contains('litro', na=False)].copy()
        else:
            # Empty dataframes
            df_kg = pd.DataFrame(columns=['valor_clean'])
            df_litro = pd.DataFrame(columns=['valor_clean'])
        
        # Frequency Counts
        # value_counts() gives exactly that: index=Amount, value=Count
        if not df_kg.empty:
            counts_kg = df_kg['valor_clean'].value_counts().sort_index()
        else:
            counts_kg = pd.Series(dtype='float64')
            
        if not df_litro.empty:
            counts_litro = df_litro['valor_clean'].value_counts().sort_index()
        else:
            counts_litro = pd.Series(dtype='float64')

        # --- PLOTTING ---
        
        # 1 Row, 2 Columns (Side by Side)
        fig, axes = plt.subplots(nrows=1, ncols=2, figsize=(14, 7), constrained_layout=True)
        fig.suptitle(f"Frequência de Volumes de Produção - Região {regiao_label}", fontsize=18, weight='bold')
        
        # Plot Kg (Left)
        plot_pie_subplot(axes[0], counts_kg, "Kg", unit_suffix=" kg")
        
        # Plot Litro (Right)
        plot_pie_subplot(axes[1], counts_litro, "Litros", unit_suffix=" litros")

        # Footer
        # Use dados_regiao (full dataset for region) to list cities, 
        # so footer appears even if no valid data for the graphs.
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.02, f"Cidades com registros na região {regiao_label}: {cidades_legenda_text}", ha='center', va='bottom', fontsize=10, wrap=True)
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        plt.savefig(out_path, dpi=150, bbox_inches='tight')
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
