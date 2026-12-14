import matplotlib.pyplot as plt
import os
import numpy as np
import pandas as pd
import sys
from IPython.display import display
import math
from stats_func import calc_stats_txt, check_files
from time import sleep
from plotting_func import plot_hist, plot_scatter, produce_good_cols_list
import argparse
import time
from datetime import datetime

'''
Call in terminal as: python CSM.py --files <datafolder(s)>
Test file: /net/s3_dataf/muon/MDT_Endcap_IIC/20261023_EMS1A08_EMS2A08_Zhen/csmMonitor_EMS1A08_CSM0_EMS2A08_CSM1_20261023_225045.csv 
'''

start = time.time()

# Arg parser for various flag options
arguments = argparse.ArgumentParser()
arguments.add_argument('--folderlist', '--list-of-folders', nargs="+", help='One or more folders to process') # Accept min 0 files
arguments.add_argument('--local', '--use-folder-struct-local', action='store_true')
arguments.add_argument('--rerun', '--rerun-over-processed-files', action='store_true')
arguments.add_argument('--plots', '--generate-individuals-plots', action='store_true')
args = arguments.parse_args()

if args.local:
    global_path = "C:/Users/svene/OneDrive/Documents/Tufts/1. Research/8. MDT Electronics Comissioning/Raw_output_offline/"
    home_path = "C:/Users/svene/OneDrive/Documents/Tufts/1. Research/8. MDT Electronics Comissioning/"
else:
    global_path = r"/net/s3_dataf/muon/MDT_Endcap_IIC/"
    home_path = r"/home/svenetia/MDTvalidationIIC/"

folders = []
if args.folderlist:
    folders = args.folderlist
else: # run over all folders available
    folders = [f for f in os.listdir(global_path) if os.path.isdir(os.path.join(global_path, f))]
    folders = [f for f in folders if "202610" not in f and "202609" not in f and "202608" not in f and "202607" not in f]

print("Folders specified: ", len(folders), "\n")
no_data = []

# confirm that provided folder exists
for i in folders:
    folder_path = global_path + i
    if os.path.exists(folder_path) == True:
        # create folder in home directory to store results
        if os.path.exists(home_path+i):
            if args.rerun:
                print(i, ": Reprocessing..")
                # Search for DAQ data in run folders & note if no data present
                run_folders = [f for f in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, f)) and "run" in f]
                DAQ_data_count = 0
                for j in run_folders:  
                    for k in os.listdir(folder_path+"/"+j):
                        if "monitor" in k and "csv" in k:
                            
                            # Analyze DAQ results
                            df_all = pd.read_csv(folder_path+"/"+j+"/"+k, delimiter=',')
                            if len(df_all)>1:
                                DAQ_data_count += 1
                                parsed1 = datetime.strptime(df_all.iloc[0,0], "%Y-%m-%dT%H:%M:%S.%f%z")
                                parsed2 = datetime.strptime(df_all.iloc[1,0], "%Y-%m-%dT%H:%M:%S.%f%z")
                                delta = parsed2-parsed1
                                # print(delta)
                                print(delta.total_seconds())
                                df_all['time'] = np.arange(0, (df_all.shape[0])*delta.total_seconds(), delta.total_seconds())
                                cols_to_ignore = ["raw", "scan", "timestamp"]
                                scan_data = df_all["scan"]
                                time_data = df_all["time"]
                                good_df = produce_good_cols_list(df_all, True, False, cols_to_ignore)
                                calc_stats_txt(df_all, True, False, cols_to_ignore, i+"/"+j, "all_stats")
                                if args.plots:
                                    plot_hist(i+"/"+j, good_df, 4, 30, 30, 150, "all_hist")
                                    plot_scatter(i+"/"+j, good_df, 4, 30, time_data, 30, 200, "all_scatter")
                                else:
                                    continue
                            else:
                                continue
                            
                if DAQ_data_count == 0:
                    no_data.append(i)
            else:
                print(i ,": Skipping already processed file.")
                continue

        else:
            os.mkdir(home_path+i)
            print(i, ": Processing..")

            # Search for DAQ data in run folders
            run_folders = [f for f in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, f)) and "run" in f]
            DAQ_data_count = 0
            for j in run_folders:
                for k in os.listdir(folder_path+"/"+j):
                    if "monitor" in k and "csv" in k:

                        # Analyze DAQ results
                        df_all = pd.read_csv(folder_path+"/"+j+"/"+k, delimiter=',')
                        if len(df_all) > 1:
                            DAQ_data_count += 1
                            parsed1 = datetime.strptime(df_all.iloc[0,0], "%Y-%m-%dT%H:%M:%S.%f%z")
                            parsed2 = datetime.strptime(df_all.iloc[1,0], "%Y-%m-%dT%H:%M:%S.%f%z")
                            delta = parsed2-parsed1
                            print(delta)
                            df_all['time'] = np.arange(0, (df_all.shape[0])*delta.seconds, delta.seconds)
                            cols_to_ignore = ["raw", "scan", "timestamp"]
                            scan_data = df_all["scan"]
                            time_data = df_all["time"]
                            good_df = produce_good_cols_list(df_all, True, False, cols_to_ignore)
                            calc_stats_txt(df_all, True, False, cols_to_ignore, i+"/"+j, "all_stats")
                            if args.plots:
                                plot_hist(i+"/"+j, good_df, 4, 30, 30, 150, "all_hist")
                                plot_scatter(i+"/"+j, good_df, 4, 30, time_data, 30, 200, "all_scatter")
                            else:
                                continue
                        else:
                            continue
            if DAQ_data_count == 0:
                no_data.append(i)

    else:
        print("No folder at path: ", folder_path)
        continue

print("Files with no monitor files: ", no_data)

summary_path = "/home/svenetia/MDTvalidationIIC/analysis_summary.txt"
with open(summary_path, 'w') as f:
        f.write("Datasets with no monitor files: \n")
        if len(no_data) > 0:
            for run in no_data:
                f.write(run)
                f.write("\n")
        else:
            f.write(f'All runs checked had DAQ data')

end = time.time()
print(f'Total runtime of program: {round(end-start, 3)} seconds')

