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

'''
Call in terminal as: python CSM.py --files <datafolder(s)>
Test file: /net/s3_dataf/muon/MDT_Endcap_IIC/20261023_EMS1A08_EMS2A08_Zhen/csmMonitor_EMS1A08_CSM0_EMS2A08_CSM1_20261023_225045.csv 
'''

# Arg parser for various flag options
arguments = argparse.ArgumentParser()
arguments.add_argument('--files', '--list-of-files', nargs="*") # Accept min 0 files
arguments.add_argument('--local', '--use-folder-struct-local', action='store_true')
args = arguments.parse_args()

if args.local:
    global_path = "C:/Users/svene/OneDrive/Documents/Tufts/1. Research/8. MDT Electronics Comissioning/Raw_output_offline/"
    home_path = "C:/Users/svene/OneDrive/Documents/Tufts/1. Research/8. MDT Electronics Comissioning/"
else:
    global_path = r"/net/s3_dataf/muon/MDT_Endcap_IIC/"
    home_path = r"/home/svenetia/MDTvalidationIIC/"

folders = []
if args.files:
    folders = args.files
else:
    print("Would you like to run over all files available (y/n)?")
    all_files = input()
    if all_files == "y":
        folders = [f for f in os.listdir(global_path) if os.path.isdir(os.path.join(global_path, f))]
        folders = [f for f in folders if "202610" not in f and "202609" not in f and "202608" not in f and "202607" not in f]
    elif all_files == "n":
        print("If you want to run over a selection of files, please use '--files' flag and specify which.")
        exit()
    else:
        print("Response not valid. Exiting.")
        exit ()

print("Folders specified: ", folders, "\n")
no_data = []

# confirm that provided folder exists
for i in folders:
    folder_path = global_path + i
    if os.path.exists(folder_path) == True:
        print("\nData folder exists: ", i)

        # create folder in home directory to store results
        if os.path.exists(home_path+i):
            print(home_path + i + " already exists. Do you want to re-run over this dataset (y/n)?")
            repeat = input()
            if repeat == "y":
                
                # Search for DAQ data in run folders & note if no data present
                run_folders = [f for f in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, f)) and "run" in f]
                DAQ_data_count = 0
                for j in run_folders:  
                    for k in os.listdir(folder_path+"/"+j):
                        if "monitor" in k:
                            DAQ_data_count += 1

                            # Analyze DAQ results
                            print("DAQ file found:", k)
                            df_all = pd.read_csv(folder_path+"/"+j+"/"+k, delimiter=',')
                            cols_to_ignore = ["raw", "scan", "timestamp"]
                            scan_data = df_all["scan"]
                            good_df = produce_good_cols_list(df_all, True, False, cols_to_ignore)
                            plot_hist(i+"/"+j, good_df, 4, 30, 30, 150, "all_hist")
                            plot_scatter(i+"/"+j, good_df, 4, 30, scan_data, 30, 150, "all_scatter")
                            calc_stats_txt(df_all, True, False, cols_to_ignore, i+"/"+j, "all_stats")
                            print("Done analyzing.")
                if DAQ_data_count == 0:
                    print(i, " has no monitor files. Noted and moving on.")
                    no_data.append(i)

            elif repeat == "n":
                print("Skipping dataset. ")

            else:
                print("This is not one of the accepted responses. Moving on to the next dataset.")

        else:
            os.mkdir(home_path+i)
            print("\n", home_path + i + " created!")

            # Search for DAQ data in run folders
            run_folders = [f for f in os.listdir(folder_path) if os.path.isdir(os.path.join(folder_path, f)) and "run" in f]
            DAQ_data_count = 0
            for j in run_folders:
                for k in os.listdir(folder_path+"/"+j):
                    if "monitor" in k:
                        DAQ_data_count += 1

                        # Analyze DAQ results
                        print("DAQ file found:", k)
                        df_all = pd.read_csv(folder_path+"/"+j+"/"+k, delimiter=',')
                        cols_to_ignore = ["raw", "scan", "timestamp"]
                        scan_data = df_all["scan"]
                        good_df = produce_good_cols_list(df_all, True, False, cols_to_ignore)
                        plot_hist(i+"/"+j, good_df, 4, 30, 30, 150, "all_hist")
                        plot_scatter(i+"/"+j, good_df, 4, 30, scan_data, 30, 150, "all_scatter")
                        calc_stats_txt(df_all, True, False, cols_to_ignore, i+"/"+j, "all_stats")
                        print("Done analyzing.")
            if DAQ_data_count == 0:
                print(i, " has no monitor files. Noted and moving on.")
                no_data.append(i)

    else:
        print("No folder at path: ", folder_path)

print("Files with no monitor files: ", no_data)
