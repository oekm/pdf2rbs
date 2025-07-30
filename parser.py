import os
import PyPDF2
import re
import pandas as pd

#from PyPDF2 import PdfReader
PATTERNS = {'F': r'(([A-Z]{2})((\.[A-Z]{2}[A-Z0-9]{2})((\.[A-Z]{2}(([1-9][0-9]{2,3})|([0-9]{2}))){1,3}(_[A-Z]{2}[0-9]{2})?)))',
            #('P', r''),
            'D': r'(([A-Za-z0-9\-\.\_]+)-([A-Z]|[A-Z]{2}[0-9]{2})-([A-Z0-9]{3,5})-([VPSFUTDXCL0-9])-([0-9]{4}(?=[._\s]|$))([0-9]{2,3})?(\.[A-Za-z0-9]{2,5})?)'}

class Document:
    '''
    '''
    def __init__(self,path):
        self.path = path
        self.id = os.path.basename(path)
        self.ext = self.get_ext()
        self.ref_list = []
        self.type = self.get_type() 
    def __str__(self):
        return f'Document(name={self.id},\t ext={self.ext},\t filepath={self.path})' 
    def __eq__(self,other):
        return self.path == other.filepath
    def get_ext(self):
        return os.path.splitext(self.path)[1].lower()
    def add_ref(self,ref):
        self.ref_list.append(ref)
    def get_type(self):
        id = self.id
        match = re.match(PATTERNS['D'], id)
        if match:
            return match.group(4)
        else:
            return None

class Tag:
    '''
    '''
    def __init__(self, id, type):
        self.id = id
        self.ref_list = []
        self.type = type
    def __str__(self):
        return f'Tag(id={self.id},\t type={self.type})'
    def __eq__(self,other):
        return self.id == other.id
    def __repr__(self):
        return self.__str__()
    def add_ref(self, ref):
        self.ref_list.append(ref)
    
class Reference:
    '''
    '''
    def __init__(self,tag,context,source,type):
        self.tag = tag
        self.context = context
        self.source = source
        self.type = type
    def __str__(self):
        return f'Reference(tag={self.tag},\t context={self.context},\t source={self.source})'


def file_finder(path):
    path_list = []
    if os.path.isfile(path):
        path_list.append(path)
    else:
        for root, dirs, files in os.walk(path):
            for file in files:
                path_list.append(os.path.join(root,file))
    return path_list              

def parser(path):
    doc_list = {}
    tag_list = {}
    for path in file_finder(path):
        curr_doc = Document(path)
        for ref in find_refs(curr_doc):
            curr_doc.add_ref(ref)
            curr_tag = Tag(ref.tag, ref.type)
            if curr_tag.id not in tag_list.keys():
                tag_list[curr_tag.id] = curr_tag
            tag_list[curr_tag.id].add_ref(ref)
                    
        doc_list[curr_doc.id] = curr_doc
    return doc_list,tag_list

    
def find_refs(document,filters=PATTERNS):
    ref_list = []
    full_text = parse_any(document)
    if full_text:
        for string in full_text:
            for filter in filters.items():
                matches = re.findall(filter[1],string)
                for match in matches:
                    tag = match[0]
                    ref = Reference(tag, string, document.id, type=filter[0])
                    ref_list.append(ref)
    return ref_list


def parse_any(Document):
    '''
    Input: direntry object
    '''
    ext = Document.ext
    match ext:
        case '':
            return
        case '.pdf':
            return parse_pdf(Document)
        case '.xls' | '.xlsx' | '.xlsm':
            return parse_xls(Document) 
        case _:
            return

def parse_pdf(Document):
    '''
    Input: pdf file path
    Output: string list
    '''
    path = Document.path
    outputArray = []
    reader = PyPDF2.PdfReader(path, strict=0)
    for page in reader.pages:
        outputArray += page.extract_text().splitlines()
    return outputArray 
        

def parse_xls(path):
    '''
    Input: xls file path
    Output: string list
    '''
    pass






testdir = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4'
testdir2 = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Scheman'
testfile = 'C:/Users/ae62922/HCP/Documents/Granskning/2025-04-17 SFA VE07 HD4/Ritning_PDF/AH-V-FBD-8-5765.PDF'


#files, tags = parser(testfile)
#for file in files.values():
    #print(file)
    #for ref in file.ref_list:
        #print('\t',ref)
#for tag in tags.values():
    #print(tag)
    #for ref in tag.ref_list:
        #print('\t',ref)

docs, tags = parser(testdir2)
doctable = pd.DataFrame(docs.values())
doctable
#for doc in docs.values():
    #print(doc.id, '(', doc.path, ')')
    #for ref in doc.ref_list:
        #print('\t', ref.tag)
#for tag in tags.values():
    #print(tag.id)
    #for ref in tag.ref_list:
        #print('\t',ref.source)
