import json
import requests
import os.path

FIX_1911 = {5782: 1911}#added because problem 5782 failed and is mislabeled, should be 1911

# the file a problem is saved to (ex: raw/md/0001-two-sum.md)
def get_filename(problem):
    return os.path.join("raw/md", problem["code"] + ".md")

def save_problem(problem, paths):
    os.makedirs("raw/md", exist_ok=True)
    completeName = get_filename(problem)
    text = lookup_problem(paths, get_num(problem))
    if text is None:
        return False
    file1 = open(completeName, "w", encoding="utf-8")
    file1.write(text)
    file1.close()
    return True

def lookup_problem(paths, problem_number):
    path = paths[problem_number]
    new_path = path.replace(" ", "%20")#swap spaces with %20 space
    url = "https://raw.githubusercontent.com/doocs/leetcode/main/" + new_path
    response = requests.get(url)
    if response.status_code == 200:
        return response.text
    else:
        print(f"Failed to download problem information. Status code: {response.status_code}")
        return None


# get the problem number from one neet code problem: code: NUM-NAME in json
def get_num(problem):
    num = int(problem["code"].split("-")[0])
    return FIX_1911.get(num, num)

#make a dic of the path -> problem number
def load_paths():
    path_nums = {}
    with open("raw/paths.txt") as f:
        for line in f:
            path = line.strip()
            folder = path.split("/")[2]
            number = int(folder.split(".")[0])
            path_nums[number] = path
    return path_nums

        
def save_all_problems(problems, paths):
    downloaded = 0
    failed = []
    for p in problems:
        if get_num(p) not in paths:
            failed.append(p["code"])
            continue
    
        if os.path.exists(get_filename(p)):
            continue
            
        if (save_problem(p, paths)):
            downloaded+=1
        else:
            failed.append(p["code"])

    print(f"Downloaded {downloaded} of {len(problems)} problems")
    print("Failed:", failed)



neetcode_file = "raw/neetcode.json"
paths_file = "raw/paths.txt"
with open(neetcode_file) as f:
    problems = json.load(f)
paths = load_paths()
# print(len(problems))
# print(len(paths))  
#print(paths[1]) #two sum
# print(paths[380]) #insert deletes
#print(problems[0])
# text = lookup_problem(paths, 1)
# print(text[:300])
# with open(neetcode_file) as f:
#     problems = json.load(f)
# paths = load_paths()
# save_all_problems(problems, paths)