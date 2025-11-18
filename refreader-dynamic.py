import os
import PyPDF2
import re
import pandas as pd
#import xlsxwriter

#from PyPDF2 import PdfReader
PATTERNS = {'F': r'(([A-Z]{2})((\.[A-Z]{2}[A-Z0-9]{2})((\.[A-Z]{2}(([1-9][0-9]{2,3})|([0-9]{2}))){1,3}(_[A-Z]{2}[0-9]{2})?)))',
            'P': r'((H[DESU]{1}\.[A-D][0-9]{2}(\.[0-9]{2}){1,3}))',
            'D': r'(([A-Z]{2}(?:\.[A-Z]{2}[A-Z0-9]{2}(?:\.[A-Z]{2}(?:[1-9][0-9]{2,3})|(?:[0-9]{2}){1,3}(?:_[A-Z]{2}[0-9]{2})?)?)?|(?:H[DESU]{1}(?:\.[A-D][0-9]{2}(?:\.[0-9]{2}){0,3})?))-([A-Z]|[A-Z]{1,2}[0-9]{2})-([A-Z0-9]{3,5})-([VPSFUTDXCL0-9])-([0-9]{4}(?=[._\-\s]|$))([0-9]{2,3})?(\.[A-Za-z0-9]{2,5})?)'
            #'D': r'((([A-Z]{2})((\.[A-Z]{2}[A-Z0-9]{2})((\.[A-Z]{2}(([1-9][0-9]{2,3})|([0-9]{2}))){1,3}(_[A-Z]{2}[0-9]{2})?)?)?|(H[DESU]{1}(\.[A-D][0-9]{2}(\.[0-9]{2}){0,3})?))-([A-Z]|[A-Z]{1,2}[0-9]{2})-([A-Z0-9]{3,5})-([VPSFUTDXCL0-9])-([0-9]{4}(?=[._\-\s]|$))([0-9]{2,3})?(\.[A-Za-z0-9]{2,5})?)'
            #'D': r'(([A-Za-z0-9\-\.\_]+)-([A-Z]|[A-Z]{1,2}[0-9]{2})-([A-Z0-9]{3,5})-([VPSFUTDXCL0-9])-([0-9]{4}(?=[._\-\s]|$))([0-9]{2,3})?(\.[A-Za-z0-9]{2,5})?)'
            }

SOURCE_CLASSES = {'Scheman': r'FB[A-Z]',
                  'Ritningar': r'5[0-9]{2}',
                  'Komponentlistor': r'ECE',
                  'Objektlistor': r'P[A-Z]{2}'
                  }   

def file_finder(path):
    '''
    Input: path to file or dir
    Output: list of absolute file paths
    '''
    path = os.path.abspath(path)
    path_list = []
    if os.path.isfile(path):
        path_list.append(path)
    else:
        for root, dirs, files in os.walk(path):
            for file in files:
                path_list.append(os.path.join(root,file))
    return path_list              

def parser(path,filters=PATTERNS):
    '''
    Input: path to file or dir, filters dict (tag: regex, ...)
    '''
    references = {
        'tag':          [],
        'type':         [],
        'context':      [],
        'source':       [],
        'source_type':  [],
        'source_ext':   []
    }
    
    file_list = file_finder(path)
    for index, file in enumerate(file_list):
        print('('+ str(index) +'/'+str(len(file_list))+') '+ file + '...')
        source = os.path.basename(file)
        source_ext = get_doc_ext(source)
        source_type = get_doc_type(source)
        
        #curr_doc = Document(file)
        for ref in find_refs(file,filters):
            references['tag'].append(ref[0])
            references['context'].append(ref[1])
            references['type'].append(ref[2])
            references['source'].append(source)
            references['source_type'].append(source_type)
            references['source_ext'].append(source_ext)
    return references
    
def find_refs(doc_path,filters):
    '''
    Input: document path, filters dict {tag: regex, ...}
    Output: list of tuples (tag, context, type)
    '''
    ref_list = []
    full_text = parse_any(doc_path)
    if full_text:
        print('- Antal rader: ' + str(len(full_text)))
        for string in full_text:
            for filter in filters.items():
                matches = re.findall(filter[1],string)
                for match in matches:
                    tag = match[0]
                    context = string
                    type = filter[0]
                    ref_list.append((tag, context, type))
    print('- Antal referenser: ' + str(len(ref_list)))
    return ref_list

def get_doc_type(doc_id,pattern=PATTERNS['D']):
    match = re.search(pattern, doc_id)
    if match:
        return match.group(4)
    else:
        return None

def get_doc_ext(doc_id):
    return os.path.splitext(doc_id)[1].lower()

def parse_any(file_path):
    ext = get_doc_ext(file_path)
    match ext:
        case '':
            return
        case '.pdf':
            return parse_pdf(file_path)
        case '.xls' | '.xlsx' | '.xlsm':
            return parse_xls(file_path) 
        case _:
            return

def parse_pdf(file_path):
    '''
    Input: pdf file path
    Output: string list
    '''
    path = file_path
    output_array = []
    reader = PyPDF2.PdfReader(path, strict=0)
    for page in reader.pages:
        output_array += page.extract_text().splitlines()
    return output_array 
        

def parse_xls(file_path):
    '''
    Input: xls file path
    Output: string list
    '''
    path = file_path
    output_array = []
    temp_df = pd.read_excel(path, sheet_name=None)
    for sheet_name, df in temp_df.items():
        output_array += df.astype(str).values.flatten().tolist()
    return output_array



def tester():
    testdir = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4'
    testdir2 = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Förteckningar'
    testfile = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Ritning_PDF/AH-V-FBD-8-5765.PDF'
    testfile2 = r'C:\Users\ae62922\HCP\Documents\Granskning\2025-04-17 SFA VE07 HD4\Ritning_PDF\HE.C31.10.07-V-570-1-0706.PDF'
    references = parser(testdir)
    table = pd.DataFrame(references)
    return(table)

def df_splitter(df):
    pass

def excel_writer(df, output_path, sheet_name):
    '''
    Input: DataFrame, output path
    Output: writes DataFrame to Excel file
    '''
    if os.path.exists(output_path):
        with pd.ExcelWriter(output_path, mode='a', engine='openpyxl', if_sheet_exists='replace') as writer:
            df.to_excel(writer, sheet_name)
    else: 
        with pd.ExcelWriter(output_path, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name)
            writer.close()
    print(f"DataFrame written to {output_path}")

def main():
    inputpath = input("Klistra in sökväg till katalog eller fil: ")
    if not os.path.exists(inputpath):
        print("Sökvägen finns inte. Avslutar programmet.")
        return
    else:
        outputpath = os.path.join(os.path.split(inputpath)[0], "references.xlsx")
        references = parser(inputpath)
        reftable = pd.DataFrame(references)
        #print(reftable)
        ftable = reftable[reftable['type'] == 'F']
        ftablerest = ftable.copy()
        tables = {}

        for index, key in enumerate(SOURCE_CLASSES.keys()):
            temp_table = ftable[ftable['source_type'].str.match(SOURCE_CLASSES[key], na=False)]
            ftablerest.drop(temp_table.index, inplace=True)
            temp_table = temp_table.groupby(['tag'])['source'].apply(','.join)
            tables[key] = temp_table

        #table1 = ftable[ftable['source_type'].str.match(SOURCE_CLASSES['List'],na=False)]
        #ftablerest.drop(ftable1.index, inplace=True)
        #ftable1 = ftable1.groupby(['tag'])['source'].apply(','.join)

        #ftable2 = ftable[ftable['source_type'].str.match(SOURCE_CLASSES['Diagram'], na=False)]
        #ftablerest.drop(ftable2.index, inplace=True)
        #ftable2 = ftable2.groupby(['tag'])['source'].apply(','.join)

        #ftable3 = ftable[ftable['source_type'].str.match(SOURCE_CLASSES['Drawing'], na=False)]
        #ftablerest.drop(ftable3.index, inplace=True)
        #ftable3 = ftable3.groupby(['tag'])['source'].apply(','.join)

        ftablerest = ftablerest.groupby(['tag'])['source'].apply(','.join)
        tables['Övriga källor'] = ftablerest

        comptable = pd.DataFrame()
        for index, key in enumerate(tables.keys()):
            if index == 0:
                comptable = tables[key]
            else:
                comptable = pd.merge(comptable, tables[key], how='outer', on='tag', suffixes=('', f'_{key}'))
        #comptable = pd.merge(pd.merge(ftable1, ftable2,how='outer', on='tag', suffixes=('_list', '_pid')), pd.merge(ftable3, ftablerest, how='outer', on='tag', suffixes=('_ritn', '_ovr')), how='outer', on='tag')
        comptable.index.name = 'Beteckning'
        #comptable.columns = ['Listor', 'Scheman', 'Ritningar', 'Övriga källor']
        comptable.columns = list(tables.keys())
        print(comptable)
        excel_writer(reftable, outputpath, 'Referenser')
        excel_writer(comptable,outputpath, 'Jämförelse')
        #ptable = reftable[reftable['type'] == 'P']
        #print(ptable)
        #dtable = reftable[reftable['type'] == 'D']
        #print(dtable)

if __name__ == "__main__":
    main()