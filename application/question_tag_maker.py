# %%
import pandas as pd

def get_questions(filename):
    new=[]
    with open(filename,'r') as f:
        data=f.read()
        data= data.strip().split("\n")
        for line in data:
            x=line.strip().split(',')
            new.append(x)
    return new
# %%
new=get_questions('../questions/new.txt')
novice=get_questions('../questions/novice.txt')
mixed=get_questions('../questions/mixed.txt')
intermediate=get_questions('../questions/intermediate.txt')
advanced=get_questions('../questions/advanced.txt')
# %%
all_tags=[]
for each in [new,novice,mixed,intermediate,advanced]:
    for question_list in each:
        all_tags+=question_list[1:]
all_tags=list(set(all_tags))
# %%
questions=[]
for each in [new,novice,mixed,intermediate,advanced]:
    for question_list in each:
        questions.append(question_list[0])
# %%

df=pd.DataFrame(columns=["questions"]+["level"]+all_tags)
df=df.drop(columns=[""])
# %%
for each,level in zip([new,novice,mixed,intermediate,advanced],['new','novice','mixed','intermediate','advanced']):
    for i, question in enumerate(each):
        to_add = [question[0], level]

        for j in range(2, len(df.columns)):
            to_add.append(df.columns[j] in question)

        df.loc[len(df)] = to_add

# %%
df = df.drop_duplicates(subset="questions", keep="last")
df.to_csv('question_tags.csv',index=True)