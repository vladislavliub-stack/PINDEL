from pathlib import Path
base=Path('app/src/main/java/ru/pindel/app')
def modify(file,replacements):
    p=base/file
    s=p.read_text()
    for old,new in replacements:
        assert old in s,(file,old[:150])
        s=s.replace(old,new,1)
    p.write_text(s)

modify('Store.java',[
('    int pendingTodos(){','''    static LocalDate todoDay(JSONObject t){
        String day=t.optString("day","");
        try{if(!day.isEmpty())return LocalDate.parse(day);}catch(java.time.DateTimeException ignored){}
        return local(t.optLong("createdAt",now()));
    }
    List<JSONObject> todosOn(LocalDate day,boolean carryOver){
        List<JSONObject> result=new ArrayList<>();
        for(JSONObject t:list(arr("todos"))){
            LocalDate planned=todoDay(t);
            if(planned.equals(day)||(carryOver&&!t.optBoolean("done")&&planned.isBefore(day)))result.add(t);
        }
        result.sort(Comparator.comparing(Store::todoDay).thenComparingLong(t->t.optLong("createdAt")));
        return result;
    }
    int pendingTodos(){'''),
('boolean saveTodo(String id,String name){','boolean saveTodo(String id,String name,LocalDate day){'),
('if(name.isEmpty()||name.length()>200)return false;','if(name.isEmpty()||name.length()>200||day==null)return false;'),
('&&Rules.nameKey(name).equals(Rules.nameKey(t.optString("name")))','&&todoDay(t).equals(day)&&Rules.nameKey(name).equals(Rules.nameKey(t.optString("name")))'),
('put(current,"name",name);save();return true;','put(current,"name",name);put(current,"day",day.toString());save();return true;')
])
p=base/'MainActivity.java'
s=p.read_text()
start=s.index(' void homeTodos(){') if ' void homeTodos(){' in s else s.index('void homeTodos(){')
end=s.index(' void todoCard(',start)
s=s[:start]+''' void homeTodos(){
     gap(body,10);title(body,"Разовые задачи");
     List<JSONObject> tasks=s.todosOn(LocalDate.now(),true);
     for(JSONObject t:tasks)todoCard(t,true);
     if(tasks.isEmpty())sub(body,"На сегодня задач нет.");
     btn(body,"＋ Добавить задачу",CARD,()->todoDialog(null));
 }
'''+s[end:]
p.write_text(s)
modify('MainActivity.java',[
(r'{"calendar","▦\nЗанятия"},{"todo","☑\nЗадачи"}',r'{"calendar","▦\nКалендарь"}'),
('case "todo":todos();break;',''),
('frame("Занятия",true);','frame("Календарь",true);'),
('if(done)sub(p,dateTime(t.optLong("completedAt"))+" · засчитано");','if(done)sub(p,dateTime(t.optLong("completedAt"))+" · засчитано");else if(Store.todoDay(t).isBefore(LocalDate.now()))sub(p,"Не выполнено · "+Store.todoDay(t).format(DATE));'),
('s.deleteTodo(id);go("todo");','s.deleteTodo(id);go(page);'),
('android.widget.AutoCompleteTextView field=new','final LocalDate[] date={t!=null?Store.todoDay(t):"calendar".equals(page)?selected:LocalDate.now()};\n     android.widget.AutoCompleteTextView field=new'),
('add(wrap,field);','add(wrap,field);TextView day=button("Дата: "+date[0].format(DATE),CARD,()->{});day.setOnClickListener(v->pickDate(date[0],d->{date[0]=d;day.setText("Дата: "+d.format(DATE));}));add(wrap,day);'),
('s.saveTodo(id,field.getText().toString())','s.saveTodo(id,field.getText().toString(),date[0])'),
('без дублей открытых задач','без дублей открытых задач на выбранную дату'),
('dialog.dismiss();go(page);','dialog.dismiss();if("calendar".equals(page)){selected=date[0];month=YearMonth.from(selected);}go(page);'),
('add(cell,dots);cell.setOnClickListener','''if(!s.todosOn(day,false).isEmpty()){View dot=new View(this);dot.setBackground(bg(sel?BG:AMBER,4));LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(5),dp(5));lp.setMargins(dp(1),dp(3),dp(1),0);dots.addView(dot,lp);}add(cell,dots);cell.setOnClickListener'''),
('if(day.isEmpty())sub(body,"На этот день задач нет.");else for(JSONObject o:day)task(body,o);','''if(day.isEmpty())sub(body,"На этот день занятий нет.");else for(JSONObject o:day)task(body,o);title(body,"Разовые задачи");List<JSONObject> todos=s.todosOn(selected,selected.equals(LocalDate.now()));if(todos.isEmpty())sub(body,"На этот день задач нет.");else for(JSONObject t:todos)todoCard(t,true);btn(body,"＋ Добавить задачу",CARD,()->todoDialog(null));'''),
('"ПИНДЕЛЬ 1.4-alpha · данные локально"','"ПИНДЕЛЬ 1.5-alpha · данные локально"')
])
p=Path('app/build.gradle');s=p.read_text();assert 'versionCode 5;' in s and "versionName '1.4-alpha'" in s;p.write_text(s.replace('versionCode 5;','versionCode 6;').replace("versionName '1.4-alpha'","versionName '1.5-alpha'"))
