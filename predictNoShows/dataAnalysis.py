import pandas as pd
import os
import matplotlib.pyplot as plt
from datetime import datetime
import scipy.stats as stats
import numpy as np

def getChiContTable(dfList):
    bList = [True, False]
    chi_contigency_table = []
    for df in dfList:
        row = []
        for b in bList:
            curDf = df[df['Showed_up'] == b]
            row.append(len(curDf))
        chi_contigency_table.append(row)
    return np.array(chi_contigency_table)

def cramersV(chi2_stat, n_samples, table_shape):
    """ Calculate Cramér's V for a contingency table """
    phi2 = chi2_stat / n_samples
    r, c = table_shape
    # Correct for bias in smaller samples or use the standard formula
    return np.sqrt(phi2 / min(r - 1, c - 1))

def runChi2Test(dfList, alpha=0.05):
    cont_table = getChiContTable(dfList)
    chi2_val, p_val, dof, exp_vals = stats.chi2_contingency(cont_table)
    totalSamples = 0
    for df in dfList:
        totalSamples += len(df)
    cramers_v_val = cramersV(chi2_val, totalSamples, cont_table.shape)
    print(f"Cramer's V value is {cramers_v_val}")
    print(f"P value is {p_val}")
    reject = False
    if p_val < alpha:
        reject = True
    rejectStr = "REJECT"
    if not reject:
        rejectStr = "CAN'T " + rejectStr
    print(rejectStr)
    return cramers_v_val, p_val, reject

raw_df = pd.read_csv(os.path.join('data', 'healthcare_noshows_appt.csv'))
main_df = raw_df.rename(columns={"Hipertension": "Hypertension", 'Date.diff': 'DayDiff', 'Handcap': 'Handicap'})
main_df = main_df.drop(columns=['ScheduledDay', 'AppointmentDay'])
print(main_df.columns)

# Patient ID dataframes

patientIdDfs = {}
for elem in main_df['PatientId'].unique():
    patientIdDfs[elem] = main_df[main_df['PatientId'] == elem]

# for i, key in enumerate(patientIdDfs):
#     print(key)
#     print(patientIdDfs[key])
#     if i == 4:
#         break

alpha = 0.05

nbrUnqiues = main_df['Neighbourhood'].unique()
nbrDict = {'title': 'Neighborhoods'}
for elem in nbrUnqiues:
    nbrDict[elem] = main_df[main_df['Neighbourhood'] == elem]
nbrDict['title'] = 'Neighborhoods'

ageUniques = sorted(main_df['Age'].unique())
ageDict = {'title': "Ages"}
for i in range(len(ageUniques) // 6):
    start = i * 6
    end = (i + 1) * 6
    ageRange = ageUniques[start:end]
    label = str(ageRange[0]) + " - " + str(ageRange[-1])
    ageDict[label] = main_df[main_df['Age'].isin(ageRange)]

testList = [{"Below 60 yrs old": main_df[main_df['Age'] < 60], "Above 60 years old": main_df[main_df['Age'] >= 60]}, 
            {"Female": main_df[main_df['Gender'] == 'F'], "Male": main_df[main_df['Gender'] == 'M']}, 
            {"Hypertensive": main_df[main_df['Hypertension'] == True], "Not Hypertensive": main_df[main_df['Hypertension'] == False]},
            {"SMS received": main_df[main_df['SMS_received'] == True], "No SMS received": main_df[main_df['SMS_received'] == False]},
            {"0 day diff": main_df[main_df['DayDiff'] == 0], "Greater than 0 day diff": main_df[main_df['DayDiff'] > 0]},
            {"Alcoholic": main_df[main_df['Alcoholism'] == True], "Non alcoholic": main_df[main_df['Alcoholism'] == False]},
            {"Handicapped": main_df[main_df['Handicap'] == True], "Not handicapped": main_df[main_df['Handicap'] == False]},
            {"Diabetic": main_df[main_df['Diabetes'] == True], "Not diabetic": main_df[main_df['Diabetes'] == False]},
            {"Scholarship": main_df[main_df['Scholarship'] == True], "No scholarship": main_df[main_df['Scholarship'] == False]},
            nbrDict, ageDict]

results = []
null_rejected = []
for item in testList:
    title = []
    dfList = []
    titleGiven = "title" in item
    for key in item:
        if not titleGiven:
            title.append(key)
        if not titleGiven or key != 'title':
            dfList.append(item[key])
    if not titleGiven:
        title.insert(1, "vs.")
        fullTitle = " ".join(title)
    else:
        fullTitle = item['title']
    print("\n" + fullTitle)
    cramers_v_val, p_val, reject = runChi2Test(dfList)
    results.append((fullTitle, cramers_v_val, p_val))
    if reject:
        null_rejected.append((fullTitle, cramers_v_val))

sorted_nullrejects = sorted(null_rejected, key=lambda x: x[1])

print()
print(results)
print()
print("Attributes that are statistically significant")
for elem in sorted_nullrejects:
    print(f"Name: {elem[0]} - Cramer's V value: {elem[1]}")

# Plot day diff and see if high day diff might lead to no shows
#plt.hist(main_df['DayDiff'], bins=20)
#plt.title("Day differential in dataset")
#plt.xlabel("Day differential")
#plt.ylabel("Count")
#plt.show()

# Plot ages in dataset
#plt.hist(all_ages, bins=20)
#plt.title("Ages in Dataset")
#plt.xlabel("Age (years)")
#plt.ylabel("Count")
#plt.show()