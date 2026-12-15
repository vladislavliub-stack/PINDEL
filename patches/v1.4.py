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
('    public static String nameKey','''    public static final int TODO_XP=3;
    public static int todoXp(boolean before,boolean after){return before==after?0:after?TODO_XP:-TODO_XP;}
    public static String nameKey''')
])
modify('Store.java',[
('{"templates","occ","sessions","ledger","achievements","drafts"}','{"templates","occ","sessions","ledger","achievements","drafts","todos"}'),
('    void transfer(JSONObject o,long at){','''    int pendingTodos(){int count=0;for(JSONObject t:list(arr("todos")))if(!t.optBoolean("done"))count++;return count;}
    int completedTodos(long from){int count=0;for(JSONObject t:list(arr("todos")))if(t.optBoolean("done")&&t.optLong("completedAt")>=from)count++;return count;}
    Set<String> todoNames(){Set<String> names=new TreeSet<>(String.CASE_INSENSITIVE_ORDER);for(JSONObject t:list(arr("todos"))){String n=t.optString("name");if(!n.isEmpty())names.add(n);}return names;}
    boolean saveTodo(String id,String name){
        name=Rules.cleanName(name);if(name.isEmpty()||name.length()>200)return false;
        JSONObject current=id==null?null:get("todos",id);
        if(id!=null&&(current==null||current.optBoolean("done")))return false;
        for(JSONObject t:list(arr("todos")))if(t!=current&&!t.optBoolean("done")&&Rules.nameKey(name).equals(Rules.nameKey(t.optString("name"))))return false;
        if(current==null){current=new JSONObject();put(current,"id",Store.id());put(current,"createdAt",now());put(current,"done",false);arr("todos").put(current);}
        put(current,"name",name);save();return true;
    }
    boolean setTodoDone(String id,boolean done){
        JSONObject t=get("todos",id);if(t==null)return false;
        int delta=Rules.todoXp(t.optBoolean("done"),done);if(delta==0)return false;
        put(t,"done",done);if(done)put(t,"completedAt",now());else t.remove("completedAt");
        addXp((done?"Задача выполнена: ":"Задача возвращена: ")+t.optString("name"),delta);save();return true;
    }
    void deleteTodo(String id){
        JSONArray a=arr("todos");for(int i=0;i<a.length();i++){JSONObject t=a.optJSONObject(i);if(t!=null&&id.equals(t.optString("id"))&&!t.optBoolean("done")){a.remove(i);save();return;}}
    }
    void transfer(JSONObject o,long at){''')
])
modify('MainActivity.java',[
(r'{"calendar","▦\nЗадачи"}',r'{"calendar","▦\nЗанятия"},{"todo","☑\nЗадачи"}'),
('case "calendar":calendar();break;','case "calendar":calendar();break;case "todo":todos();break;'),
('frame("Задачи",true);','frame("Занятия",true);'),
(':"Новая задача",false)',':"Новое занятие",false)'),
('"Сохранить задачу",LIME','"Сохранить занятие",LIME'),
('"＋ Добавить задачу",CARD,()->editor(null,null)','"＋ Добавить занятие",CARD,()->editor(null,null)'),
('"＋ Добавить задачу",LIME,()->editor(null,null)','"＋ Добавить занятие",LIME,()->editor(null,null)'),
('btn(body,"＋ Начать свободное занятие",LIME,this::free);}', 'btn(body,"＋ Начать свободное занятие",LIME,this::free);homeTodos();}'),
('title(body,"По занятиям");','sub(total,"Разовые задачи: "+s.completedTodos(from)+" · "+(s.completedTodos(from)*Rules.TODO_XP)+" XP за выполненные");title(body,"По занятиям");'),
('void calendar(){','''void homeTodos(){
     gap(body,10);title(body,"Разовые задачи · "+s.pendingTodos());
     int shown=0;for(JSONObject t:Store.list(s.arr("todos")))if(!t.optBoolean("done")&&shown++<3)todoCard(t,false);
     if(s.pendingTodos()==0)sub(body,"Нет открытых задач.");
     btn(body,"＋ Добавить задачу",CARD,()->todoDialog(null));
     btn(body,"Все задачи",CARD,()->go("todo"));
 }
 void todos(){
     frame("Задачи",true);sub(body,"Разовые дела · +3 XP за выполнение. Без секундомера.");
     btn(body,"＋ Новая задача",LIME,()->todoDialog(null));
     title(body,"Нужно сделать · "+s.pendingTodos());
     List<JSONObject> all=Store.list(s.arr("todos"));
     for(JSONObject t:all)if(!t.optBoolean("done"))todoCard(t,true);
     if(s.pendingTodos()==0)sub(body,"Все дела закрыты.");
     title(body,"Выполнено · "+s.completedTodos(0));
     all.sort((a,b)->Long.compare(b.optLong("completedAt"),a.optLong("completedAt")));
     int shown=0;for(JSONObject t:all)if(t.optBoolean("done")){if(shown++>=50){sub(body,"Показаны 50 последних выполненных задач.");break;}todoCard(t,true);}
     if(shown==0)sub(body,"Пока ничего не выполнено.");
 }
 void todoCard(JSONObject t,boolean full){
     final String id=t.optString("id");final boolean done=t.optBoolean("done");LinearLayout p=panel(body),r=row();
     CheckBox cb=new CheckBox(this);cb.setText(t.optString("name"));cb.setTextColor(done?MUTED:FG);cb.setTextSize(16);cb.setChecked(done);
     if(done)cb.setPaintFlags(cb.getPaintFlags()|android.graphics.Paint.STRIKE_THRU_TEXT_FLAG);
     r.addView(cb,new LinearLayout.LayoutParams(0,-2,1));TextView reward=text("+3 XP",14,LIME,true);r.addView(reward,new LinearLayout.LayoutParams(-2,-2));add(p,r);
     if(done)sub(p,dateTime(t.optLong("completedAt"))+" · засчитано");
     cb.setOnCheckedChangeListener((v,checked)->{
         s=new Store(this);if(s.setTodoDone(id,checked))toast(checked?"Молодец! +3 XP":"Задача возвращена · -3 XP");go(page);
     });
     if(full&&!done){LinearLayout actions=row();weighted(actions,button("Изменить",CARD,()->todoDialog(id)));weighted(actions,button("Удалить",CARD,()->new AlertDialog.Builder(this).setTitle("Удалить задачу?").setMessage(t.optString("name")).setNegativeButton("Нет",null).setPositiveButton("Удалить",(d,w)->{s=new Store(this);s.deleteTodo(id);go("todo");}).show()));add(p,actions);}
 }
 void todoDialog(String id){
     s=new Store(this);JSONObject t=id==null?null:s.get("todos",id);if(id!=null&&(t==null||t.optBoolean("done")))return;
     android.widget.AutoCompleteTextView field=new android.widget.AutoCompleteTextView(this);field.setSingleLine(true);field.setTextColor(FG);field.setHint("Например, помыть посуду");field.setInputType(1);field.setThreshold(1);
     field.setAdapter(new ArrayAdapter<String>(this,android.R.layout.simple_dropdown_item_1line,new ArrayList<String>(s.todoNames())));
     if(t!=null)field.setText(t.optString("name"),false);
     LinearLayout wrap=col();wrap.setPadding(dp(20),dp(10),dp(20),dp(4));add(wrap,field);
     AlertDialog dialog=new AlertDialog.Builder(this).setTitle(id==null?"Новая задача":"Изменить задачу").setView(wrap).setNegativeButton("Отмена",null).setPositiveButton("Сохранить",null).create();
     dialog.setOnShowListener(d->dialog.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{s=new Store(this);if(!s.saveTodo(id,field.getText().toString())){field.setError("Нужно название до 200 символов, без дублей открытых задач");return;}dialog.dismiss();go(page);}));
     dialog.show();field.requestFocus();if(dialog.getWindow()!=null)dialog.getWindow().setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_ALWAYS_VISIBLE);
 }
 void calendar(){'''),
('"ПИНДЕЛЬ 1.3-alpha · данные локально"','"ПИНДЕЛЬ 1.4-alpha · данные локально"')
])
p=Path('app/build.gradle');s=p.read_text();assert 'versionCode 4;' in s and "versionName '1.3-alpha'" in s;p.write_text(s.replace('versionCode 4;','versionCode 5;').replace("versionName '1.3-alpha'","versionName '1.4-alpha'"))
p=Path('tests/RulesTest.java');s=p.read_text();old='System.out.println("41 rule checks: OK");';assert old in s;p.write_text(s.replace(old,'eq(Rules.todoXp(false,true),3);eq(Rules.todoXp(true,true),0);eq(Rules.todoXp(true,false),-3);eq(Rules.todoXp(false,false),0);eq(Rules.todoXp(false,true)+Rules.todoXp(true,false)+Rules.todoXp(false,true),3);System.out.println("46 rule checks: OK");'))
