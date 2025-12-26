# text file reader

def text_file_reader(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    return content