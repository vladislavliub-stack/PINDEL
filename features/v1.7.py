from pathlib import Path
base=Path('app/src/main/java/ru/pindel/app')
def modify(file,replacements):
    p=base/file
    s=p.read_text()
    for old,new in replacements:
        assert old in s,(file,old[:150])
        s=s.replace(old,new,1)
    p.write_text(s)

modify('Rules.java',[
('    public static final int TODO_XP=3;', '''    public static final int TODO_XP=3;
    private static final int[] TODO_REWARDS={3,10,20,40,100};
    public static int todoRarity(int rarity){return rarity>=0&&rarity<TODO_REWARDS.length?rarity:0;}
    public static int todoReward(int rarity){return TODO_REWARDS[todoRarity(rarity)];}
    public static int todoXp(boolean before,boolean after,int rarity){return before==after?0:after?todoReward(rarity):-todoReward(rarity);}''')
])
modify('Store.java',[
('    int completedTodos(long from){','''    static int todoReward(JSONObject t){return t.optBoolean("done")?t.optInt("earnedXp",Rules.todoReward(t.optInt("rarity"))):Rules.todoReward(t.optInt("rarity"));}
    int completedTodoXp(long from){int total=0;for(JSONObject t:list(arr("todos")))if(t.optBoolean("done")&&t.optLong("completedAt")>=from)total+=todoReward(t);return total;}
    int completedTodos(long from){'''),
('boolean saveTodo(String id,String name,LocalDate day){','boolean saveTodo(String id,String name,LocalDate day,int rarity){'),
('put(current,"day",day.toString());save();return true;','put(current,"day",day.toString());put(current,"rarity",Rules.todoRarity(rarity));save();return true;'),
('int delta=Rules.todoXp(t.optBoolean("done"),done);if(delta==0)return false;','if(t.optBoolean("done")==done)return false;int reward=todoReward(t);int delta=done?reward:-reward;'),
('if(done)put(t,"completedAt",now());else t.remove("completedAt");','if(done){put(t,"completedAt",now());put(t,"earnedXp",reward);}else{t.remove("completedAt");t.remove("earnedXp");}')
])
modify('MainActivity.java',[
('(s.completedTodos(from)*Rules.TODO_XP)','s.completedTodoXp(from)'),
(' void todoCard(JSONObject t,boolean full){',''' static final String[] TODO_RARITY_NAMES={"Обычная","Необычная","Редкая","Эпическая","Легендарная"};
 static final int[] TODO_RARITY_COLORS={0xffd4d4d8,0xff1eff00,0xff479dff,0xffb36bff,0xffff8000};
 void todoCard(JSONObject t,boolean full){'''),
('final boolean done=t.optBoolean("done");LinearLayout p=panel(body),r=row();','final boolean done=t.optBoolean("done");final int rarity=Rules.todoRarity(t.optInt("rarity")),rewardXp=Store.todoReward(t),rarityColor=TODO_RARITY_COLORS[rarity];LinearLayout p=panel(body),r=row();'),
('cb.setTextColor(done?MUTED:FG);','cb.setTextColor(done?MUTED:rarityColor);'),
('TextView reward=text("+3 XP",14,LIME,true);','TextView reward=text("+"+rewardXp+" XP",14,rarityColor,true);'),
('add(p,r);\n     if(done)sub(p,dateTime(t.optLong("completedAt"))','add(p,r);add(p,text(TODO_RARITY_NAMES[rarity],12,rarityColor,true));\n     if(done)sub(p,dateTime(t.optLong("completedAt"))'),
('toast(checked?"Молодец! +3 XP":"Задача возвращена · -3 XP")','toast(checked?"Молодец! +"+rewardXp+" XP":"Задача возвращена · -"+rewardXp+" XP")'),
('add(wrap,day);\n     AlertDialog dialog=','''add(wrap,day);
     sub(wrap,"Редкость задачи");
     final int[] quality={t==null?0:Rules.todoRarity(t.optInt("rarity"))};
     final TextView choice=button("",CARD,()->{});
     Runnable refreshQuality=()->{choice.setText(TODO_RARITY_NAMES[quality[0]]+"  ·  +"+Rules.todoReward(quality[0])+" XP  ▾");choice.setTextColor(TODO_RARITY_COLORS[quality[0]]);};
     refreshQuality.run();add(wrap,choice);
     choice.setOnClickListener(v->{
         String[] labels=new String[5];for(int i=0;i<5;i++)labels[i]=TODO_RARITY_NAMES[i]+"  ·  +"+Rules.todoReward(i)+" XP";
         new AlertDialog.Builder(this).setTitle("Редкость задачи").setSingleChoiceItems(labels,quality[0],(d,i)->{quality[0]=i;refreshQuality.run();d.dismiss();}).setNegativeButton("Отмена",null).show();
     });
     AlertDialog dialog='''),
('s.saveTodo(id,field.getText().toString(),date[0])','s.saveTodo(id,field.getText().toString(),date[0],quality[0])'),
('ПИНДЕЛЬ 1.6-alpha · данные локально','ПИНДЕЛЬ 1.7-alpha · данные локально')
])
p=Path('app/build.gradle');s=p.read_text();assert 'versionCode 7;' in s and "versionName '1.6-alpha'" in s;p.write_text(s.replace('versionCode 7;','versionCode 8;').replace("versionName '1.6-alpha'","versionName '1.7-alpha'"))
p=Path('tests/RulesTest.java');s=p.read_text();old='System.out.println("46 rule checks: OK");';assert old in s;p.write_text(s.replace(old,'eq(Rules.todoReward(0),3);eq(Rules.todoReward(1),10);eq(Rules.todoReward(2),20);eq(Rules.todoReward(3),40);eq(Rules.todoReward(4),100);eq(Rules.todoReward(-1),3);eq(Rules.todoReward(5),3);eq(Rules.todoXp(false,true,4),100);eq(Rules.todoXp(true,false,4),-100);eq(Rules.todoXp(true,true,4),0);eq(Rules.todoXp(false,true,3)+Rules.todoXp(true,false,3),0);System.out.println("57 rule checks: OK");'))
