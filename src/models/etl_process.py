import pandas as pd
import numpy as np
import os
import gc

def run_etl():
    print("=== STARTING ETL PROCESS ===")
    
    # Use absolute path to ensure accuracy
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    clean_dir = os.path.join(data_dir, "clean")
    os.makedirs(clean_dir, exist_ok=True)
    
    dengue_path = os.path.join(data_dir, "dengue_minsa.csv")
    renipress_path = os.path.join(data_dir, "renipress.csv")
    shp_path = os.path.join(base_dir, "location", "DISTRITOS.shp")
    
    # ----------------------------------------------------
    # 1. CLEANING DENGUE MINSA
    # ----------------------------------------------------
    print("\n[1/5] Loading and cleaning dengue_minsa.csv...")
    df_dengue = pd.read_csv(dengue_path, sep=";", low_memory=False)
    initial_dengue_rows = len(df_dengue)
    print(f"Initial dengue cases rows: {initial_dengue_rows}")
    
    # Drop duplicates
    dengue_dups = df_dengue.duplicated().sum()
    df_dengue = df_dengue.drop_duplicates()
    print(f"Removed duplicate rows: {dengue_dups}")
    
    # Convert string columns to uppercase and strip
    str_cols = ['departamento', 'provincia', 'distrito', 'enfermedad', 'sexo', 'tipo_edad']
    for col in str_cols:
        df_dengue[col] = df_dengue[col].astype(str).str.upper().str.strip()
        
    # Standardize Ubigeo (6 digits, string)
    df_dengue['ubigeo'] = df_dengue['ubigeo'].astype(str).str.replace(r'\.0$', '', regex=True).str.zfill(6)
    
    # Clean Age
    df_dengue['edad'] = pd.to_numeric(df_dengue['edad'], errors='coerce')
    
    # Normalize age to years based on tipo_edad
    def normalize_age_to_years(row):
        age = row['edad']
        unit = row['tipo_edad']
        if pd.isnull(age) or pd.isnull(unit):
            return np.nan
        if unit == 'A':
            return age
        elif unit == 'M':
            return age / 12.0
        elif unit == 'D':
            return age / 365.0
        else:
            return age
            
    df_dengue['edad_anos'] = df_dengue.apply(normalize_age_to_years, axis=1)
    
    # Filter valid ages (0 <= age <= 120) and non-null
    invalid_age_mask = (df_dengue['edad_anos'] < 0) | (df_dengue['edad_anos'] > 120) | df_dengue['edad_anos'].isnull()
    invalid_age_count = invalid_age_mask.sum()
    df_dengue = df_dengue[~invalid_age_mask]
    print(f"Removed cases with invalid/outlier ages (>120 or <0): {invalid_age_count}")
    
    # Create age groups
    def categorize_age(age):
        if age < 10:
            return '0-9 AÑOS'
        elif age < 20:
            return '10-19 AÑOS'
        elif age < 30:
            return '20-29 AÑOS'
        elif age < 40:
            return '30-39 AÑOS'
        elif age < 50:
            return '40-49 AÑOS'
        elif age < 60:
            return '50-59 AÑOS'
        else:
            return '60+ AÑOS'
            
    df_dengue['rango_edad'] = df_dengue['edad_anos'].apply(categorize_age)
    df_dengue['localidad'] = df_dengue['localidad'].fillna('DESCONOCIDO').str.upper().str.strip()
    df_dengue['diagnostic'] = df_dengue['diagnostic'].fillna('NO ESPECIFICADO').str.upper().str.strip()
    
    final_dengue_rows = len(df_dengue)
    print(f"Cleaned dengue cases rows: {final_dengue_rows} (Removed {initial_dengue_rows - final_dengue_rows} rows in total)")
    
    # ----------------------------------------------------
    # 2. CLEANING RENIPRESS
    # ----------------------------------------------------
    print("\n[2/5] Loading and cleaning renipress.csv...")
    df_reni = pd.read_csv(renipress_path, sep=";", low_memory=False)
    initial_reni_rows = len(df_reni)
    print(f"Initial RENIPRESS rows: {initial_reni_rows}")
    
    df_reni = df_reni.drop_duplicates()
    reni_str_cols = ['INSTITUCION', 'NOMBRE', 'CLASIFICACION', 'TIPO_ESTABLECIMIENTO', 
                     'DEPARTAMENTO', 'PROVINCIA', 'DISTRITO', 'DIRECCION', 'ESTADO', 'CATEGORIA']
    for col in reni_str_cols:
        if col in df_reni.columns:
            df_reni[col] = df_reni[col].astype(str).str.upper().str.strip()
            
    df_reni['UBIGEO'] = df_reni['UBIGEO'].astype(str).str.replace(r'\.0$', '', regex=True).str.zfill(6)
    
    inactive_count = (df_reni['ESTADO'] != 'ACTIVO').sum()
    df_reni = df_reni[df_reni['ESTADO'] == 'ACTIVO']
    print(f"Removed inactive health establishments: {inactive_count}")
    
    df_reni['NORTE'] = pd.to_numeric(df_reni['NORTE'], errors='coerce')
    df_reni['ESTE'] = pd.to_numeric(df_reni['ESTE'], errors='coerce')
    
    peru_lat_min, peru_lat_max = -19.0, 1.0
    peru_lon_min, peru_lon_max = -82.0, -67.0
    
    invalid_coords_mask = (
        (df_reni['NORTE'].notnull() & ~df_reni['NORTE'].between(peru_lat_min, peru_lat_max)) |
        (df_reni['ESTE'].notnull() & ~df_reni['ESTE'].between(peru_lon_min, peru_lon_max))
    )
    invalid_coords_count = invalid_coords_mask.sum()
    df_reni.loc[invalid_coords_mask, ['NORTE', 'ESTE']] = np.nan
    print(f"Identified and set invalid/outlier coordinates to NaN: {invalid_coords_count}")

    # ----------------------------------------------------
    # 3. GEOPANDAS SHAPEFILE CENTROIDS
    # ----------------------------------------------------
    print("\n[3/5] Loading shapefile and calculating centroids...")
    district_centroids = {}
    
    try:
        import geopandas as gpd
        if os.path.exists(shp_path):
            gdf_shp = gpd.read_file(shp_path)
            ubigeo_col = None
            for col in gdf_shp.columns:
                if col.upper() in ['UBIGEO', 'IDDIST', 'CODDIST', 'COD_DIST', 'CD_DIST', 'CD_DIS', 'UBIGEO_R']:
                    ubigeo_col = col
                    break
            if ubigeo_col:
                gdf_shp[ubigeo_col] = gdf_shp[ubigeo_col].astype(str).str.zfill(6)
                if gdf_shp.crs != 'epsg:4326':
                    gdf_shp = gdf_shp.to_crs('epsg:4326')
                centroids = gdf_shp.geometry.centroid
                for idx, row in gdf_shp.iterrows():
                    ubigeo_val = row[ubigeo_col]
                    district_centroids[ubigeo_val] = {
                        'lat': centroids.geometry.iloc[idx].y,
                        'lon': centroids.geometry.iloc[idx].x
                    }
                print(f"Extracted centroids for {len(district_centroids)} districts.")
        else:
            print("Shapefile not found!")
    except Exception as e:
        print("Geopandas error or shapefile missing:", e)

    # ----------------------------------------------------
    # 4. BUILDING STAR SCHEMA
    # ----------------------------------------------------
    print("\n[4/5] Building Star Schema...")

    # A. Geography Dimension
    dengue_geogs = df_dengue[['ubigeo', 'departamento', 'provincia', 'distrito']].drop_duplicates(subset=['ubigeo'])
    reni_geogs = df_reni[['UBIGEO', 'DEPARTAMENTO', 'PROVINCIA', 'DISTRITO']].drop_duplicates(subset=['UBIGEO'])
    reni_geogs.columns = ['ubigeo', 'departamento', 'provincia', 'distrito']
    dim_geo = pd.concat([dengue_geogs, reni_geogs], ignore_index=True).drop_duplicates(subset=['ubigeo'])
    
    reni_counts = df_reni.groupby('UBIGEO').size().reset_index(name='num_establecimientos')
    reni_counts.columns = ['ubigeo', 'num_establecimientos']
    dim_geo = dim_geo.merge(reni_counts, on='ubigeo', how='left')
    dim_geo['num_establecimientos'] = dim_geo['num_establecimientos'].fillna(0).astype(int)
    
    def get_geo_coords(row):
        ub = row['ubigeo']
        if ub in district_centroids:
            return district_centroids[ub]['lat'], district_centroids[ub]['lon']
        reni_sub = df_reni[(df_reni['UBIGEO'] == ub) & df_reni['NORTE'].notnull() & df_reni['ESTE'].notnull()]
        if len(reni_sub) > 0:
            return reni_sub['NORTE'].mean(), reni_sub['ESTE'].mean()
        return np.nan, np.nan
        
    coords = dim_geo.apply(get_geo_coords, axis=1)
    dim_geo['latitud'] = [c[0] for c in coords]
    dim_geo['longitud'] = [c[1] for c in coords]

    # B. Disease Dimension
    diseases = df_dengue[['enfermedad', 'diagnostic']].drop_duplicates().reset_index(drop=True)
    diseases['id_enfermedad'] = diseases.index
    dim_enfermedad = diseases[['id_enfermedad', 'enfermedad', 'diagnostic']]

    # C. Time Dimension
    times = df_dengue[['ano', 'semana']].drop_duplicates().sort_values(['ano', 'semana']).reset_index(drop=True)
    times['id_tiempo'] = times['ano'].astype(str) + "-W" + times['semana'].astype(str).str.zfill(2)
    dim_tiempo = times[['id_tiempo', 'ano', 'semana']]

    # D. Establishments Dimension
    dim_est = df_reni[['COD_IPRESS', 'NOMBRE', 'CLASIFICACION', 'CATEGORIA', 'UBIGEO', 'DIRECCION', 'NORTE', 'ESTE']].copy()
    dim_est.columns = ['id_ipress', 'nombre', 'clasificacion', 'categoria', 'ubigeo', 'direccion', 'latitud', 'longitud']

    # E. Fact Tables
    df_dengue_mapped = df_dengue.merge(dim_enfermedad, on=['enfermedad', 'diagnostic'], how='left')
    df_dengue_mapped['id_tiempo'] = df_dengue_mapped['ano'].astype(str) + "-W" + df_dengue_mapped['semana'].astype(str).str.zfill(2)
    
    fact_casos = df_dengue_mapped[['ubigeo', 'id_enfermedad', 'id_tiempo', 'edad_anos', 'rango_edad', 'sexo', 'localidad']].copy()
    fact_casos.index.name = 'id_caso'
    fact_casos = fact_casos.reset_index()

    fact_agrupado = fact_casos.groupby(['ubigeo', 'id_enfermedad', 'id_tiempo', 'rango_edad', 'sexo']).size().reset_index(name='num_casos')

    # ----------------------------------------------------
    # 5. SAVING TO PARQUET
    # ----------------------------------------------------
    print("\n[5/5] Saving datasets to clean parquet files...")
    dim_geo.to_parquet(os.path.join(clean_dir, "dim_geografia.parquet"), index=False)
    dim_enfermedad.to_parquet(os.path.join(clean_dir, "dim_enfermedad.parquet"), index=False)
    dim_tiempo.to_parquet(os.path.join(clean_dir, "dim_tiempo.parquet"), index=False)
    dim_est.to_parquet(os.path.join(clean_dir, "dim_establecimiento.parquet"), index=False)
    fact_casos.to_parquet(os.path.join(clean_dir, "fact_casos_dengue.parquet"), index=False, compression="snappy")
    fact_agrupado.to_parquet(os.path.join(clean_dir, "fact_casos_dengue_agrupados.parquet"), index=False, compression="snappy")
    
    print("\n=== ETL PROCESS COMPLETED SUCCESSFULLY! ===")

if __name__ == "__main__":
    run_etl()
