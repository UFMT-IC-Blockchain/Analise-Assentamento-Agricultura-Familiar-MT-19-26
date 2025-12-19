import textwrap
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib.gridspec import GridSpec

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


def clean_value_float(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    if not s:
        return None
    # Replace comma with dot
    s = s.replace(',', '.')
    
    try:
        return float(s)
    except ValueError:
        return None


def plot_horizontal_income(ax, unique_values, frequencies, title, color_hex, fixed_ylim=None):
    """
    Plots a horizontal bar chart where:
    - Y Axis = Income Values (Sorted Ascending)
    - X Axis = Frequency (Count)
    """
    if len(unique_values) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.set_title(title, fontsize=11, weight='bold')
        ax.axis('off')
        return

    # Create Y positions
    y_pos = np.arange(len(unique_values))
    
    # Plot Horizontal Bar
    bars = ax.barh(y_pos, frequencies, color=color_hex, height=0.7, edgecolor='none')
    
    ax.set_title(title, fontsize=12, weight='bold')
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False) # Also remove bottom spine as we don't need X axis ticks
    
    # Remove X ticks
    ax.set_xticks([])
    
    # Set Y ticks and labels (The Income Values)
    # Format labels
    y_labels = []
    for val in unique_values:
        if isinstance(val, (int, float)):
            val_str = f"R\\$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            if val.is_integer():
                 val_str = val_str.replace(",00", "")
        else:
            # Assume it's already a formatted string (e.g. from binning)
            # Escape $ for matplotlib just in case it's in the string
            val_str = str(val).replace("R$", "R\\$")
        y_labels.append(val_str)
        
    ax.set_yticks(y_pos)
    ax.set_yticklabels(y_labels, fontsize=10)
    
    # Add Frequency Labels at the end of bars
    max_freq = max(frequencies) if len(frequencies) > 0 else 0
    
    for i, bar in enumerate(bars):
        width = bar.get_width()
        freq = frequencies[i]
        
        # Label: "5 famílias" or just "5"
        label_text = f"{freq} famílias" if freq > 1 else f"{freq} família"
        
        ax.text(width + (max_freq * 0.02), bar.get_y() + bar.get_height()/2, 
                label_text, 
                ha='left', va='center', fontsize=9, color='black')

    # Adjust x limits to make room for labels
    if max_freq == 0:
        ax.set_xlim(0, 1) # Default width if no data
    else:
        ax.set_xlim(0, max_freq * 1.3)
    
    # Set fixed ylim if provided (to maintain consistent bar thickness across plots)
    if fixed_ylim is not None:
        ax.set_ylim(-0.5, fixed_ylim - 0.5)



def get_global_edges(series):
    """
    Calculates global bin edges for the entire dataset using the skewed data strategy.
    Returns a list of edges if binning is appropriate (unique > 10), or None otherwise.
    """
    vals = series.apply(clean_value_float).dropna()
    if len(vals) == 0:
        return None
    unique_vals = sorted(vals.unique())
    
    if len(unique_vals) <= 10:
        return None # Discrete case, no bins
        
    # Skew logic
    min_val = vals.min()
    max_val = vals.max()
    p90 = vals.quantile(0.90)
    
    is_skewed = (max_val > p90 * 1.2) and (p90 > min_val)
    
    if is_skewed:
        edges = np.linspace(min_val, p90, 10).tolist() + [max_val]
        edges = sorted(list(set(edges)))
    else:
        # Standard linear cut
        _, edges = pd.cut(vals, 10, right=True, include_lowest=True, retbins=True)
        edges = edges.tolist()
        
    return edges

def process_income_data(series, global_edges=None):
    """
    Processes income data:
    - If global_edges provided, uses them to bin data (ensuring consistent ranges).
    - If unique values <= 10 (and no global_edges): returns unique values and frequencies.
    - If unique values > 10 (and no global_edges): bins locally (fallback).
    - Also counts missing/empty values and prepends "Não informado" if any exist.
    """
    cleaned = series.apply(clean_value_float)
    na_count = cleaned.isna().sum()
    vals = cleaned.dropna()
    
    labels = []
    counts_list = []

    if len(vals) > 0:
        if global_edges is not None:
            # Use global edges for consistent bins
            bins = pd.cut(vals, bins=global_edges, right=True, include_lowest=True)
            
            # Use categories from the result itself to ensure alignment
            # (pd.cut returns Categorical, so value_counts usually respects categories, 
            # but we explicitly reindex to be safe and ensure zero-count bins are included)
            counts = bins.value_counts(sort=False)
            
            # The categories in 'bins' (Categorical) are the intervals
            all_categories = bins.cat.categories
            counts = counts.reindex(all_categories, fill_value=0)
            
            labels = []
            for i, interval in enumerate(counts.index):
                left = interval.left
                right = interval.right
                
                def fmt(v):
                    s = f"R\\$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                    if v.is_integer():
                        s = s.replace(",00", "")
                    return s

                if i == 0:
                    labels.append(f"Até {fmt(right)}")
                else:
                    labels.append(f"{fmt(left)} a {fmt(right)}")
            
            counts_list = counts.values.tolist()
            
        else:
            # Local logic (Discrete or Local Binning)
            unique_vals = sorted(vals.unique())
            
            if len(unique_vals) <= 10:
                counts = vals.value_counts().sort_index()
                labels = counts.index.tolist()
                counts_list = counts.values.tolist()
            else:
                # Fallback to local binning (should generally not happen if global_edges is passed for continuous vars)
                # But kept for safety
                # Reuse logic from get_global_edges but applied locally
                local_edges = get_global_edges(series) # This effectively recalculates for local
                if local_edges:
                     return process_income_data(series, global_edges=local_edges)
                else:
                    # Should not reach here if len > 10
                    counts = vals.value_counts().sort_index()
                    labels = counts.index.tolist()
                    counts_list = counts.values.tolist()

    # Prepend Não informado if there are missing values
    if na_count > 0:
        labels.insert(0, "Não informado")
        counts_list.insert(0, na_count)
    elif global_edges is not None and len(vals) > 0:
         # Even if no NA, we might want to keep the "Não informado" placeholder if we want STRICTLY same layout?
         # User didn't explicitly ask for NA placeholder when count is 0.
         # But for consistent comparison, maybe?
         # "as faixa seriam as msms". Bins are ranges. "Não informado" is a category.
         # Usually only shown if exists.
         pass
                
    return labels, counts_list


def run():
    print("Iniciando geração do Gráfico 26...")
    _, data_dir, images_dir = ensure_dirs()
    try:
        cities_xlsx = cities_xlsx_path(data_dir)
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    # Column Indices (0-based)
    # G = 6 (Cidade)
    # GQ = 198 (Renda do Lote)
    # GR = 199 (Renda Fora do Lote)
    idx_cidade = 6
    idx_gq = 198
    idx_gr = 199
    
    max_idx = max(idx_cidade, idx_gq, idx_gr)
    if df.shape[1] <= max_idx:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {max_idx}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_gq = df.columns[idx_gq]
    col_gr = df.columns[idx_gr]
    
    print(f"Coluna Cidade: {col_cidade}")
    print(f"Coluna GQ (Renda Lote): {col_gq}")
    print(f"Coluna GR (Renda Fora): {col_gr}")

    # --- CALCULATE GLOBAL BIN EDGES ---
    # This ensures that all regions use the same income ranges (bins)
    # facilitating comparison.
    print("Calculando faixas de renda globais...")
    edges_gq = get_global_edges(df[col_gq])
    edges_gr = get_global_edges(df[col_gr])
    
    if edges_gq:
        print(f"Faixas globais para Renda Lote definidas ({len(edges_gq)-1} faixas).")
    else:
        print("Renda Lote tratada como discreta (valores únicos).")
        
    if edges_gr:
        print(f"Faixas globais para Renda Fora definidas ({len(edges_gr)-1} faixas).")
    else:
        print("Renda Fora tratada como discreta (valores únicos).")

    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        # 1. Renda Lote (GQ)
        u_vals_gq, freq_gq = process_income_data(dados_regiao[col_gq], global_edges=edges_gq)
        
        # 2. Renda Fora (GR)
        u_vals_gr, freq_gr = process_income_data(dados_regiao[col_gr], global_edges=edges_gr)

        # --- PLOTTING ---
        # Calculate figure height dynamically
        # Minimum height for margins and headers: ~3 inches
        # Height per bar: 0.5 inches
        # Ensure we have at least a minimum height corresponding to e.g. 10 bars
        n_bars_1 = len(u_vals_gq)
        n_bars_2 = len(u_vals_gr)
        max_bars = max(n_bars_1, n_bars_2)
        
        # Minimum bars to avoid tiny plots
        min_bars_threshold = 10
        calc_bars = max(max_bars, min_bars_threshold)
        
        base_height = 3.0
        bar_height_factor = 0.5
        fig_height = base_height + (calc_bars * bar_height_factor)
        
        # Pass the same ylim to both plots to ensure 1 bar unit = same physical height
        # If one plot has 10 bars and the other 50, we want the 10 bars to sit at the bottom
        # and not stretch to fill the 50-bar height.
        fixed_ylim = calc_bars

        fig = plt.figure(figsize=(14, fig_height))
        # Increase left margin to avoid cutting off Y labels (which can be long like "R$ 1.200,00 a R$ 2.400,00")
        # Increase wspace to avoid overlapping between left chart bars/text and right chart Y labels
        gs = GridSpec(1, 2, figure=fig, wspace=0.45, left=0.25, right=0.95)
        
        # Panel A (Left)
        ax1 = fig.add_subplot(gs[0, 0])
        plot_horizontal_income(ax1, u_vals_gq, freq_gq, "Renda do Lote (Produção)", color_hex="#2ca02c", fixed_ylim=fixed_ylim) # Green

        # Panel B (Right)
        ax2 = fig.add_subplot(gs[0, 1])
        plot_horizontal_income(ax2, u_vals_gr, freq_gr, "Renda Fora do Lote (Externa)", color_hex="#1f77b4", fixed_ylim=fixed_ylim) # Blue

        # Main Title
        plt.suptitle(f"Escala de Renda Familiar (Mensal) - Região {regiao_label}", fontsize=16, weight='bold')

        # Footer
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            # Wrap text
            wrapped_text = "\n".join(textwrap.wrap(f"Cidades com registros na região {regiao_label}: {cidades_legenda_text}", width=120))
            
            # Adjust layout to make room for footer
            plt.subplots_adjust(bottom=0.15)
            fig.text(0.5, 0.02, wrapped_text, ha='center', va='bottom', fontsize=10)
        else:
            plt.tight_layout()
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        plt.savefig(out_path, dpi=150) 
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
