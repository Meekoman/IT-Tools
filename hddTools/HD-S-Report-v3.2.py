import sys
import re
import numpy as np
from operator import itemgetter
import pandas as pd
from itertools import chain

#Report vars
drives4 = []
report = []  
health_pct = []
pot_sort = []
split_idx = []
sectorArray = []
#Search String vars
search_string = "  -- Physical Disk Information"
hddID = "Hard Disk Model ID"
sn = "Hard Disk Serial Number"
size = "Total Size"
pot = "Power On Time"
poh = "Power On Hours"
ltw = "Lifetime Writes"
health = "Health"
perf = "Performance"
sector = "sector"
fw = "Firmware"
error = "error"
defect = 'Grown defect'
se = ["sector", "error"]
http = "http"
unknown = "unknown"
end = ["ATA Information", "Properties"]
linux = False

#List of 1 to 4, excluding 5
array = list(range(1, 5))

def printOptions():
    print("\nAvailable Output Formats:")
    print("1 - Health Sort")
    print("2 - SN, Health, Sector")
    print("3 - Simplified All")
    print("4 - All\n")
    print("0 - See an example\n")
#End of printOptions()

#Takes in an integer as input
def printExampleOutput(num):
    if num == 1:
        print("\n   -- Physical Disk Information - Disk: #1: INTEL SSDSC2KB038T8 --\n" + 
            "Hard Disk Serial Number  . . . . . . . . . . . . : PHYF112300Y83P8EGN\n" + 
            "Health . . . . . . . . . . . . . . . . . . . . . : ################---- 81 % (Good)\n" + 
            "The status of the solid state disk is PERFECT. Problematic or weak sectors were not found.\n")
    elif num == 2:
        print("\n  -- Physical Disk Information - Disk: #0: INTEL SSDSC2KB038T8 --\n" + 
            "Hard Disk Serial Number  . . . . . . . . . . . . : PHYF112300QG3P8EGN\n" + 
            "Lifetime Writes  . . . . . . . . . . . . . . . . : 991.13 TB\n" + 
            "Health . . . . . . . . . . . . . . . . . . . . . : ##########---------- 52 % (Fair)\n" + 
            "There are 8 bad sectors on the disk surface. The contents of these sectors were moved to the spare area.\n")
    elif num == 3:
        print("\n  -- Physical Disk Information - Disk: #0: INTEL SSDSC2KB038T8 --\n" + 
            "Hard Disk Model ID . . . . . . . . . . . . . . . : INTEL SSDSC2KB038T8\n" + 
            "Firmware Revision  . . . . . . . . . . . . . . . : XCV10132\n" + 
            "Hard Disk Serial Number  . . . . . . . . . . . . : PHYF112300QG3P8EGN\n" + 
            "Total Size . . . . . . . . . . . . . . . . . . . : 3662827 MB\n" + 
            "Power On Time  . . . . . . . . . . . . . . . . . : 1258 days, 13 hours\n" + 
            "Power On Hours . . . . . . . . . . . . . . . . . : 30205 hours\n" + 
            "Lifetime Writes  . . . . . . . . . . . . . . . . : 991.13 TB\n" + 
            "Health . . . . . . . . . . . . . . . . . . . . . : ##########---------- 52 % (Fair)\n" + 
            "Performance  . . . . . . . . . . . . . . . . . . : #################### 100 % (Excellent)\n" + 
            "There are 8 bad sectors on the disk surface. The contents of these sectors were moved to the spare area.\n")
    elif num == 4:
        print("\n  -- Physical Disk Information - Disk: #0: INTEL SSDSC2KB038T8 --\n\n" + 
            "Hard Disk Summary\n" + 
            "-------------------\n" + 
            "Hard Disk Number . . . . . . . . . . . . . . . . : 0\n" + 
            "Interface  . . . . . . . . . . . . . . . . . . . : S-ATA Gen3\n" + 
            "Disk Controller  . . . . . . . . . . . . . . . . : Avago Adapter, SAS3 3008 Fury -StorPort (PCICC_010700&DT_0) [VEN: 1000, DEV: 0097] Version: 2.51.25.1, 8-30-2018\n" + 
            "Disk Location  . . . . . . . . . . . . . . . . . : Bus Number 0, Target Id 0, LUN 0, Device: 1\n" + 
            "Hard Disk Model ID . . . . . . . . . . . . . . . : INTEL SSDSC2KB038T8\n" + 
            "Firmware Revision  . . . . . . . . . . . . . . . : XCV10132\n" + 
            "Hard Disk Serial Number  . . . . . . . . . . . . : PHYF112300QG3P8EGN\n" + 
            "Total Size . . . . . . . . . . . . . . . . . . . : 3662827 \n" + 
            "Power State  . . . . . . . . . . . . . . . . . . : Active\n" + 
            "Device Type  . . . . . . . . . . . . . . . . . . : Fixed Disk\n" + 
            "Current Temperature  . . . . . . . . . . . . . . : 22 Â°C\n" + 
            "Maximum Temperature (Ever Measured)  . . . . . . : 25 Â°C, 3/31/2025 7:31:42 PM\n" + 
            "Minimum Temperature (Ever Measured)  . . . . . . : 21 Â°C, 3/31/2025 6:15:46 PM\n" + 
            "Power On Time  . . . . . . . . . . . . . . . . . : 1258 days, 13 hours\n" + 
            "Estimated Remaining Lifetime . . . . . . . . . . : 153 days\n" + 
            "Lifetime Writes  . . . . . . . . . . . . . . . . : 991.13 TB\n" + 
            "Health . . . . . . . . . . . . . . . . . . . . . : ##########---------- 52 % (Fair)\n" + 
            "Performance  . . . . . . . . . . . . . . . . . . : #################### 100 % (Excellent)\n\n" + 
            "There are 8 bad sectors on the disk surface. The contents of these sectors were moved to the spare area.\n" + 
            "At this point, warranty replacement of the disk is not yet possible, only if the health drops further.\n" + 
            "It is recommended to examine the log of the disk regularly. All new problems found will be logged there.\n" + 
            "The TRIM feature of the SSD is supported and enabled for optimal performance.\n" + 
            "It is recommended to continuously monitor the hard disk status.\n")
    else:
        print("Invalid number")
#End of printExampleOutput

#Have user decide how he/she want the report formatted
def outputPicker():
    functionOption = None
    example = None

    while functionOption not in array:
        try:
            functionOption = int(input("Please enter an output format (Press 'Enter' to reprint menu): "))
            if functionOption == 0:
                while example not in array:
                    try:
                        example = int(input("Which example output would you like to see? Press 'Enter' to see options: "))
                        printExampleOutput(example)
                    except ValueError:
                        print("Invalid input. Please enter a numeric value.")
                        printOptions()
                #End of example help menu
                example = None
            
            elif functionOption not in array:
                print("Invalid input. Please try again. Press 'Enter' to reprint menu.")
        except ValueError:
            print("Invalid input. Please enter a numeric value.")
            printOptions()
    #End of while loop
    return functionOption
#End of outputPicker()

#Check if input file name was entered
if len(sys.argv) > 1:
    inputFile = sys.argv[1]
else:
    inputFile = input("Please enter input file: ")

#Open input file
with open (inputFile, encoding= "ISO-8859-1") as myfile:
    # For each line, read to a string
    for line in myfile:
        report.append(line)
        if "Linux" in line:
            linux = True

# Function to add a value to a specified column
def add_value(df, column_name, value, index):
    if column_name in df.columns:
        df.loc[index, column_name] = value
        return df
    else:
        print(f"Column '{column_name}' does not exist in the DataFrame.")

def add_poh_column(df):
    if poh not in df.columns:
        # Add the new column with NaN values (or any default value)
        df[poh] = pd.NA
        # Find the index of the 'pot' column
        pot_index = df.columns.get_loc(pot)
        # Reorder columns to place the new column at the index of 'pot'
        cols = list(df.columns)
        cols.insert(pot_index + 1, cols.pop(-1))  # Move the new column to the index after 'pot'
        df = df[cols]  # Reindex the DataFrame with the new order
        return df
    else:
        print(f"The column '{poh}' exists in the DataFrame.")
        return df


def dataframeCleanup(df):
    first_colon = 1
    for columnName in df:
        if 'Health' in columnName or 'Performance' in columnName:
            df[columnName] = df[columnName].str.replace(r'\D', '', regex=True)
            df[columnName] = df[columnName].str.strip()
        elif any(col in columnName for col in ('Newline', 'Bad Sectors', 'Issues')): 
            return df
        #Else if column contains a colon. 
        #If dataframe is sorted, sometimes the first or last row (Being tested in elif) 
        #won't contain a colon, but the other values in the column will.
        elif any(col in columnName for col in ('Model', fw, 'Serial Number', size, poh, pot, ltw, defect)):
            if not df[columnName].isnull().any():
                # Split once and store in a temporary variable
                parts = df[columnName].str.split(': ', n=1, expand=True)
                
                # Check if the second column (index 1) exists and contains a digit
                # \d matches any digit 0-9
                idx = 1
                if idx in parts.columns and parts[idx].str.contains(r'\d', na=False).any():
                    df[columnName] = parts[idx].str.strip()
                #Remove first word in 'Model' if there is more than one word
                if 'Model' in columnName:
                    splits = df['Model'].str.split()
                    drops = splits.apply(lambda l: l[1:] if len(l) > 1 else l)
                    df['Model'] = drops.str.join('_')
            else:
                #If value is None, NaN, replace with -1
                df[columnName] = df[columnName].fillna(str(-1))
    return df

#Create a new dataframe column using an existing column;
#specifically, comvert bytes like MB (9) to a decimal for sorting purposes
def bytesToUnits(s: str, *, default: int = 99) -> int:
    """
    Return a numeric unit based on mapping.
    """
    #Mapping
    unit_to_bytes = {
        'B': 0,
        'KB': 1,
        'MB': 2,
        'GB': 3,
        'TB': 4,
        'PB': 5,
        'EB': 6
    }
    if s != None:
        # Normalise the string
        cleaned = s.upper().replace(' ', '')

        # Split into numeric and unit parts, iterate through string
        i = 0
        while i < len(cleaned) and (cleaned[i].isdigit() or cleaned[i] == '.'):
            i += 1

        unit_part = cleaned[i:]

            # Mapping of accepted units → multiplier

        if unit_part in unit_to_bytes:
            return unit_to_bytes[unit_part]
        else: #empty
            return default
    else:
        return default



#Option 5
def refactor(option):
    driveIndex = 0
    selection = []
    issues = "Issues"
    sectors = "Bad Sectors"
    errors = "Errors"
    nl = "Newline"

 ### Variable to change if you want to sort by a different value ###
 # Valid values (Output dependent):
 # - health
 # - size
 # - pot 
 # - ltw
 # - fw
 # - sn
 # - sectors
 # - errors
 # - defect

    sortBy = defect

### ###

    if linux:
        maxLines = 23
    else:
        maxLines = 28

    #Build list of information containing each drive
    if option == 1:
        selection = [sn, health, defect]
        sort = True
    elif option == 2:
        selection = [sn, health, ltw, defect]
        sort = True
    elif option == 3:
        selection = [fw, sn, size, pot, ltw, health, perf, defect]
        sort = True
    else:
        sort = False

    selection.insert(0, 'Model')
    selection.insert(0, search_string)
    selection.append(issues)
    selection.append(sectors)
    selection.append(errors)
    selection.append(nl)
    drives = pd.DataFrame(columns=selection)

    # s = current string
    # idx = string index
    for idx, s in enumerate(report):
  #      print("286 - idx:", idx)
        if search_string in s:
            first_line = True
            if option < 4:
                add_value(drives, search_string, s, driveIndex)
            subset = selection.copy()

            #Calculate the number of lines between drives
            # Count lines from here to the next ' -- ' marker
            maxLines = next((j - idx - 1 for j in range(idx + 1, len(report)) if ' -- ' in report[j]), -1)
           # print("296 - Max Lines:", maxLines)

            # i is line number
            for i in range(maxLines):
                target_line = report[idx + i]
                
                for word in subset:
                    if word in target_line:
                        if pot in target_line:
                            add_value(drives, pot, target_line, driveIndex)
                            pattern = r'\d+'
                            match = re.findall(pattern, target_line)
                            if poh not in drives.columns:
                                drives = add_poh_column(drives)
                            if match:
                                hours = int(match[0]) * 24 + int(match[1])
                                h = f"    Power On Hours  . . . . . . . . . . . . . . . . . : {hours} hours\n"
                                add_value(drives, poh, h, driveIndex)
                            break
                        elif defect in target_line:
                            pattern = r'\d+'
                            match = re.findall(pattern, target_line)
                            d = f"    Grown Defects . . . . . . . . . . . . . . . . . . : {int(match[0])} \n"
                            add_value(drives, defect, d, driveIndex)
                            subset.remove(defect)
                            break
                        else:
                            add_value(drives, word, target_line, driveIndex)
                            subset.remove(word)
                            break

                #Search for Sectors/Errors
                if option != 4:
                    if (any(w in target_line for w in se) and 
                    http not in target_line):
                        sectorArray.append(target_line)
                else:
                    if any(w in target_line for w in end):
                        drives4.append("\n")
                        break
                    elif i == (maxLines - 1):
                        drives4.append("\n\n")
                    else: 
                        drives4.append(target_line)
            #End of loop that collects individual drive info

            #Add list of sectors to drives dataframe
            if len(sectorArray) > 0:
                s = " ".join(sectorArray[:1])
                add_value(drives, issues, s, driveIndex)

                #Single out Bad Sector value
                if "bad sector" in s:
                    bad_sec = ''.join(re.findall(r'\d', s))
                    add_value(drives, sectors, bad_sec, driveIndex)
                else:
                    add_value(drives, sectors, '', driveIndex)

                #Single out Error value
                if "error" in s:
                    err = ''.join(re.findall(r'\d', s))
                    add_value(drives, errors, err, driveIndex)
                else:
                    add_value(drives, errors, '', driveIndex)
            else:
                #Add empty value
                add_value(drives, issues, '', driveIndex)
                add_value(drives, sectors, '', driveIndex)
                add_value(drives, errors, '', driveIndex)
            add_value(drives, nl, "\n\n", driveIndex)

            #Check if drive isn't SAS, set defect to 0.
            value = drives.loc[driveIndex, defect]
            if pd.isna(value) or (isinstance(value, str) and not value.strip()):
                d = f"    Grown Defects . . . . . . . . . . . . . . . . . . : \n"
                add_value(drives, defect, d, driveIndex)

            sectorArray.clear()
            driveIndex += 1
    #End of loop that records all drive info

    
    #Replace NaN values
    for column in drives.columns:
        drives[column] = drives[column].fillna(f"    {column}\n")

    #Convert 'drives' list into numpy array
    dMatrix = np.array(drives)

    #Sort by drive health
    if sort:
        if sortBy != sn:
            drives['Sorted'] = drives[sortBy].apply(lambda x: int(re.search(r'(\d+)', x).group()) 
                                                    if re.search(r'(\d+)', x) else float('inf'))
        else:
            drives['Sorted'] = drives[sortBy].apply(lambda x: re.search(r':\s*([A-Za-z0-9]+)', x).group(1) 
                                                    if re.search(r':\s*([A-Za-z0-9]+)', x) else "")


        #Debugging
        pd.set_option('display.max_rows', len(drives))
    #    print(drives.sort_values(by='Sorted', ascending=True))

        # Sort the DataFrame by the new column, then drop the column if not needed
        if sortBy == health:
            sorted_df = drives.sort_values(by='Sorted', ascending=True).drop(columns=['Sorted'])
        #elif sortBy == sn:
        #    sorted_df = drives.sort_values("Hard Disk Serial Number", key=lambda col: col.map(nat_key), ascending=True)
        elif sortBy in [defect, errors, sectors]:
            sorted_df = drives.sort_values(by='Sorted', ascending=False).drop(columns=['Sorted'])
        else:
            sorted_df = drives.sort_values(by='Sorted', ascending=True).drop(columns=['Sorted'])

        #npArray used for original reporting format (v1)
        npArray = sorted_df.to_numpy()
        #print(sorted_df)
    else:
        if option != 4:
            npArray = dMatrix


    #Remove the extra sectors, errors columns, and Power on Time from report
    npArray = np.delete(npArray, -2, axis=1)
    npArray = np.delete(npArray, -2, axis=1)
    npArray = np.delete(npArray, 5, axis=1)


    #Cleanup sorted_df
    if sort:
#        print(sorted_df[defect].notna().sum())
        sorted_df.rename(columns={'  -- Physical Disk Information':'Disk #'}, inplace=True)
        sorted_df.rename(columns={'Hard Disk Serial Number':'Serial Number'}, inplace=True)
        sorted_df = dataframeCleanup(sorted_df)
        sorted_df = sorted_df.drop('Newline', axis=1)
        sorted_df = sorted_df.drop('Disk #', axis=1)
        if pot in selection:
            sorted_df = sorted_df.drop(pot, axis=1)

#        print("dtype:", sorted_df[defect].dtype)
#        print("non-null count:", sorted_df[defect].notna().sum())
#        print("sample values:", sorted_df[defect].head(20).tolist())
        cols = sorted_df[[defect, sectors]].apply(pd.to_numeric, errors='coerce').astype('Int64')
        sorted_df[sectors] = cols.max(axis=1, skipna=True)
        sorted_df = sorted_df.drop(defect, axis=1)

#        print(sorted_df[[defect, sectors]].dtypes)
#        print(sorted_df[[defect, sectors]].head(10))
#        print(sorted_df[[defect, sectors]].unique()[:10])   

    #Add columns for Database usability
    #Sort by Lifetime writes, add column to sort by bytes
#    print(sorted_df.columns)
    if ltw in selection:
        sorted_df['LTW Bytes to Units'] = sorted_df['Lifetime Writes'].apply(lambda x: bytesToUnits(x, default=99))
        pd.set_option('display.max_rows', len(sorted_df))
        print(sorted_df)

    #Check if user entered an output file name
    if len(sys.argv) > 2:
        outputFile = sys.argv[2]
    else:
        outputFile = input("Please enter new output file name: ")

    if option != 4:
        #Write to output file
        summaryFile = "Summary-" + outputFile
        with open(outputFile, 'wb'):
            npArray.tofile(outputFile, sep=' ', format='%s')
        if sort:
             summaryFile = "Summary-" + outputFile
             with open(summaryFile, 'w') as f:
                 f.write(sorted_df.to_string())
                 sortStatement = "\n\nSorted by: " + sortBy
                 f.write(sortStatement)
    else:
        #Write to output file
        of = open(outputFile, 'w')
        of.writelines(drives4)
        of.close()
#End of refactor()


#Check if function was entered
if len(sys.argv) > 3:
    functionOption = int(sys.argv[3])
else:
    #functionOption = 0
    printOptions()
    functionOption = outputPicker()
#End of if-else statement


if functionOption == 0:
    printOptions()
    outputPicker()
elif functionOption >= 0 and functionOption <= 4:
    refactor(functionOption)
else:
    print("Error. Exiting. Try running the program again.")