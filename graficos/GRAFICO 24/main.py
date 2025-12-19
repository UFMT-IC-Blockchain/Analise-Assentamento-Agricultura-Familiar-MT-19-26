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


def plot_value_freq_chart(ax, unique_values, frequencies, title, color_map_offset=0, is_currency=False):
    """
    Plots a bar chart where:
    - Height = Value (Magnitude)
    - X-axis = Sorted Unique Values
    - Top Annotation = Value
    - Bottom Annotation = Frequency (Count)
    """
    if len(unique_values) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.set_title(title, fontsize=10, weight='bold')
        ax.axis('off')
        return

    # Prepare data for plotting
    numeric_values = [v for v in unique_values if isinstance(v, (int, float))]
    max_height = max(numeric_values) if numeric_values else 0
    
    # If we only have "Não informado", give it a dummy height for layout or just 0
    # But usually we have some data. If max_height is 0, set it to 1 to avoid errors
    if max_height == 0:
        max_height = 1

    plot_heights = []
    for v in unique_values:
        if isinstance(v, (int, float)):
            plot_heights.append(v)
        else:
            # "Não informado" or other non-numeric: height = 0
            plot_heights.append(0)

    x = range(len(unique_values))
    
    # Generate colors
    cmap = plt.get_cmap("tab20c")
    color = cmap(color_map_offset % 20)
    
    # Plot Bar (Height = plot_heights)
    bars = ax.bar(x, plot_heights, color=color, width=0.8, edgecolor='none')
    
    ax.set_title(title, fontsize=11, weight='bold')
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    # ax.spines['left'].set_visible(False) # Keep left spine visible
    # ax.yaxis.set_visible(False) # Keep Y axis visible
    
    # Remove standard X ticks but keep the axis line
    ax.set_xticks([])
    ax.set_xlabel("Índice dos Valores", fontsize=10)
    
    # Add labels
    for i, bar in enumerate(bars):
        height = bar.get_height()
        val = unique_values[i]
        freq = frequencies[i]
        
        # Top Label (The Value)
        if isinstance(val, (int, float)):
            if is_currency:
                # Format: R$ 1.234,56
                val_str = f"R$ {val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            else:
                # Format: No decimal if integer
                val_str = f"{int(val)}" if val.is_integer() else f"{val:.1f}"
        else:
            # "Não informado"
            val_str = "Não Informado"
        
        ax.text(bar.get_x() + bar.get_width()/2, height + (max_height * 0.01), val_str, 
                ha='center', va='bottom', fontsize=9, fontweight='bold', rotation=45 if len(unique_values)>10 else 0)
        
        # Bottom Label (The Frequency)
        # We place it slightly below y=0
        ax.text(bar.get_x() + bar.get_width()/2, - (max_height * 0.05), f"{freq}x", 
                ha='center', va='top', fontsize=9, color='blue')

    # Adjust y limits to make room for top labels
    ax.set_ylim(0, max_height * 1.2)
    # Adjust x limits
    ax.set_xlim(-0.5, len(unique_values) - 0.5)


def run():
    print("Iniciando geração do Gráfico 24...")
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
    # G = 6
    # FU = 176
    # FV = 177
    # FW = 178
    idx_cidade = 6
    idx_fu = 176
    idx_fv = 177
    idx_fw = 178
    
    max_idx = max(idx_cidade, idx_fu, idx_fv, idx_fw)
    if df.shape[1] <= max_idx:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {max_idx}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_fu = df.columns[idx_fu]
    col_fv = df.columns[idx_fv]
    col_fw = df.columns[idx_fw]
    
    print(f"Coluna Cidade: {col_cidade}")
    print(f"Coluna FU (Consumo): {col_fu}")
    print(f"Coluna FV (Venda): {col_fv}")
    print(f"Coluna FW (Valor): {col_fw}")

    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        # 1. Consumo Mensal (FU)
        # Get raw values to check for NaNs
        raw_fu = dados_regiao[col_fu].apply(clean_value_float)
        vals_fu_valid = raw_fu.dropna()
        counts_fu = vals_fu_valid.value_counts().sort_index()
        u_vals_fu = counts_fu.index.tolist()
        freq_fu = counts_fu.values.tolist()
        
        # Check for NaN
        na_fu = raw_fu.isna().sum()
        if na_fu > 0:
            u_vals_fu.append("Não informado")
            freq_fu.append(na_fu)

        # 2. Venda Mensal (FV)
        raw_fv = dados_regiao[col_fv].apply(clean_value_float)
        vals_fv_valid = raw_fv.dropna()
        counts_fv = vals_fv_valid.value_counts().sort_index()
        u_vals_fv = counts_fv.index.tolist()
        freq_fv = counts_fv.values.tolist()
        
        na_fv = raw_fv.isna().sum()
        if na_fv > 0:
            u_vals_fv.append("Não informado")
            freq_fv.append(na_fv)

        # 3. Valor Comercializado (FW)
        raw_fw = dados_regiao[col_fw].apply(clean_value_float)
        vals_fw_valid = raw_fw.dropna()
        counts_fw = vals_fw_valid.value_counts().sort_index()
        u_vals_fw = counts_fw.index.tolist()
        freq_fw = counts_fw.values.tolist()
        
        na_fw = raw_fw.isna().sum()
        if na_fw > 0:
            u_vals_fw.append("Não informado")
            freq_fw.append(na_fw)

        # --- PLOTTING ---
        fig = plt.figure(figsize=(20, 7))
        gs = GridSpec(1, 3, figure=fig)

        # Panel A (Left)
        ax1 = fig.add_subplot(gs[0, 0])
        plot_value_freq_chart(ax1, u_vals_fu, freq_fu, "Consumo Mensal (Qtd Exata)", color_map_offset=0)

        # Panel B (Center)
        ax2 = fig.add_subplot(gs[0, 1])
        plot_value_freq_chart(ax2, u_vals_fv, freq_fv, "Venda Mensal (Qtd Exata)", color_map_offset=4)

        # Panel C (Right)
        ax3 = fig.add_subplot(gs[0, 2])
        plot_value_freq_chart(ax3, u_vals_fw, freq_fw, "Valor Comercializado (R$ Exato)", color_map_offset=8, is_currency=True)

        # Main Title
        plt.suptitle(f"Escala de Produção e Faturamento (Agroindústria) - Região {regiao_label}", fontsize=16, weight='bold')

        # Footer
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            # Wrap text
            wrapped_text = "\n".join(textwrap.wrap(f"Cidades com registros na região {regiao_label}: {cidades_legenda_text}", width=140))
            
            # Adjust layout to make room for footer
            plt.subplots_adjust(bottom=0.15)
            fig.text(0.5, 0.02, wrapped_text, ha='center', va='bottom', fontsize=10)
        else:
            plt.tight_layout()
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        plt.savefig(str(out_path), dpi=150) 
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
