import os
import PyPDF2
import re
import pandas as pd

#from PyPDF2 import PdfReader
PATTERNS = {'F': r'(([A-Z]{2})((\.[A-Z]{2}[A-Z0-9]{2})((\.[A-Z]{2}(([1-9][0-9]{2,3})|([0-9]{2}))){1,3}(_[A-Z]{2}[0-9]{2})?)))',
            'P': r'((H[DESU]{1}\.[A-D][0-9]{2}(\.[0-9]{2}){1,3}))',
            'D': r'(([A-Za-z0-9\-\.\_]+)-([A-Z]|[A-Z]{1,2}[0-9]{2})-([A-Z0-9]{3,5})-([VPSFUTDXCL0-9])-([0-9]{4}(?=[._\-\s]|$))([0-9]{2,3})?(\.[A-Za-z0-9]{2,5})?)'}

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
    Input: path to file or dir, filters dict (tag: regex)
    '''
    references = {
        'tag':          [],
        'type':         [],
        'context':      [],
        'source':       [],
        'source_type':  [],
        'source_ext':   []
    }
    
    for file in file_finder(path):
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
    Input: document path, filters dict (tag: regex)
    Output: list of Reference objects
    '''
    ref_list = []
    print('Scannar '+ doc_path + '...')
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
        print(match.group(4))
        return match.group(4)
    else:
        return None

def get_doc_ext(doc_id):
    return os.path.splitext(doc_id)[1].lower()

def parse_any(file_path):
    '''
    Input: direntry object
    '''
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



def tester():
    testdir = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4'
    testdir2 = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Förteckningar'
    testfile = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Ritning_PDF/AH-V-FBD-8-5765.PDF'
    testfile2 = r'C:\Users\ae62922\HCP\Documents\Granskning\2025-04-17 SFA VE07 HD4\Ritning_PDF\HE.C31.10.07-V-570-1-0706.PDF'
    references = parser(testdir)
    print('Antal referenser: ' + str(len(references['tag'])))
    table = pd.DataFrame(references)
    print('Antal rader: ' + str(len(table)))
    return(table)

if __name__ == "__main__":
    print(tester())
