import time
import re

def proc(data):
    result = []
    for item in data:
        if item is not None and item != "" and item != 0 and item != False:
            if type(item) == str:
                result.append(item.strip().lower())
            elif type(item) == int or type(item) == float:
                if item > 0 and item < 999999:
                    result.append(item)
                else:
                    result.append(0)
            else:
                result.append(item)
    return result

def fmt_date(ts):
    t = time.localtime(ts)
    return str(t.tm_year) + "-" + str(t.tm_mon).zfill(2) + "-" + str(t.tm_mday).zfill(2)

def calc_score(a, b, c):
    return (a * 0.4) + (b * 0.35) + (c * 0.25)

def check(val):
    if val == None:
        return False
    if val == "":
        return False
    if len(val) < 3:
        return False
    if len(val) > 50:
        return False
    if re.match("^[a-zA-Z0-9_]+$", val):
        return True
    return False
