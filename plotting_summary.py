import matplotlib.pyplot as plt
import os
import numpy as np
import pandas as pd
import sys
from IPython.display import display
import math
from stats_func import calc_stats_txt, check_files
from time import sleep
from tqdm import tqdm
from plotting_func import plot_hist, plot_scatter, produce_good_cols_list
import argparse

# Create list of folders

stat_param = "mean"
save_folder = "Results"
path = r"/home/svenetia/MDTvalidationIIC/"
only_folders = [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f)) and ("pycache") not in f and "git" not in f and "old_format" not in f]

pd.set_option('display.max_rows', None)
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
pd.set_option('display.max_colwidth', None)

short = []
short_folder = []
long = []
long_folder = []
bar_files = []
bar_data = []
bar_names = []
df_all = pd.DataFrame({
    'General Parameter': pd.Series(dtype='str'),
    'File':  pd.Series(dtype='str'),
    'Specific Parameter': pd.Series(dtype='str'),
    'Value':  pd.Series(dtype='float'),
})

dict = {
    "AVDD_display_V": "Mezz",
    "DVDD_display_V": "Mezz",
    "Temp_display_C": "Mezz",
    "VDD2V5_display_V": "SCA",
    "VDD1V2_display_V": "SCA",
    "Temp_display": "SCA",
    "master_117_VSSA_display_V": "lpGBT",
    "master_117_VDDTX_display_V": "lpGBT",
    "master_117_VDDRX_display_V": "lpGBT",
    "master_117_VDD_display_V": "lpGBT",
    "master_117_VDDA_display_V": "lpGBT",
    "master_117_Temp_display_C": "lpGBT",
    "master_117_VREF_display_V": "lpGBT",
    "slave_115_VSSA_display_V": "lpGBT",
    "slave_115_VDDTX_display_V": "lpGBT",
    "slave_115_VDDRX_display_V": "lpGBT",
    "slave_115_VDD_display_V": "lpGBT",
    "slave_115_VDDA_display_V": "lpGBT",
    "slave_115_Temp_display_C": "lpGBT",
    "slave_115_VREF_display_V": "lpGBT",
    "slave_115_VTRX_display_V": "lpGBT",
}

for key, subkey in dict.items():
    print("MATCHING: ", key, ", ", subkey)
    for folder in only_folders:
        files = os.listdir(path+folder)
        for file in files:
            if "stats" in file:
                # Import txt to dataframe, set headers
                cols = ["param", "min", "max", "mean", "stddev", "datatype"]
                df = pd.read_csv(path+folder+"/"+file, skiprows=3, header = None, sep=r'\s+')
                df.columns = cols
                df=df.set_index("param")
                max_time = df.at["time", "max"]
                if max_time < 3600: # do not include runs shorter than 1 hour
                    # print(f'Not enough data for {folder}. Skipping.')
                    if file not in short:
                        short_folder.append(folder)
                        short.append(file)
                else:
                    if file not in long:
                        long_folder.append(folder)
                        long.append(file)
                        for i in range(0, (len(df))):
                            if key in df.iloc[i].name and subkey in df.iloc[i].name:
                                general_parameter = subkey+"_"+key
                                new_row = pd.DataFrame([{
                                'General Parameter': general_parameter,
                                'File':  file,
                                'Specific Parameter': df.iloc[i].name,
                                'Value':  df.loc[(df.iloc[i].name), stat_param]
                                }])
                                df_all = pd.concat([df_all, new_row], ignore_index = True)

    fig = plt.figure()
    plt.hist(df_all.loc[(df_all["General Parameter"] == general_parameter), "Value"])
    plt.title(key+", "+subkey)
    fig_save_path = r'/home/svenetia/MDTvalidationIIC/' + save_folder +'/'+subkey+"_"+key+".png"
    plt.savefig(fig_save_path, bbox_inches="tight")
    plt.close()

df_all.to_csv(r'/home/svenetia/MDTvalidationIIC/' + save_folder + '/summary.txt', sep='\t', index=False)

summary_path = "/home/svenetia/MDTvalidationIIC/" + save_folder+ "/file_lengths.txt"
with open(summary_path, 'w') as f:
        f.write("Datasets skipped because of length: \n")
        if len(short) > 0:
            for run in short:
                f.write(run)
                f.write("\n")
        f.write("\n Datasets that are long enough: \n")
        if len(long) > 0:
            for file in long:
                f.write(file)
                f.write("\n")
        f.write("\n These folders do NOT have a corresponding long file: \n")
        if len(short_folder) > 0:
            for folder in short_folder:
                if folder not in long_folder:
                    f.write(folder)
                    f.write("\n")