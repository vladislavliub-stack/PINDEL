from pathlib import Path
base=Path('app/src/main/java/ru/pindel/app')
def modify(file, replacements):
    p=base/file
    s=p.read_text()
    for old,new in replacements:
        assert old in s, (file,old[:150])
        s=s.replace(old,new,1)
    p.write_text(s)
modify('Rules.java', [
('value.trim().replaceAll("(?U)\\\\s+"," ")','cleanName(value)'),
('typed.trim().replaceAll("(?U)\\\\s+"," ")','cleanName(typed)'),
('    public static String nameKey', '''    public static String cleanName(String value){
        if(value==null)return "";
        StringBuilder out=new StringBuilder(); boolean space=false;
        for(int i=0;i<value.length();){int cp=value.codePointAt(i);i+=Character.charCount(cp);
            if(Character.isWhitespace(cp)||Character.isSpaceChar(cp)||cp==0x85){space=out.length()>0;continue;}
            if(space)out.append(' ');space=false;out.appendCodePoint(cp);
        }return out.toString();
    }
    public static final long FREE_HOUR=3600000L;
    public static int freeState(long now,long confirmed){long delta=Math.max(0,now-confirmed);return delta>=2*FREE_HOUR?2:delta>=FREE_HOUR?1:0;}
    public static int freeXp(long seconds,boolean sport){return (int)Math.min(sport?60:240,Math.max(0,seconds)/60);}
    public static String nameKey'''),
('if(minutes==0)return 0; int cap=', 'if(minutes==0)return 0; if(free&&planned==0)return freeXp(seconds,sport); int cap=')
])
modify('Store.java', [
('{"templates","occ","sessions","ledger","achievements"}','{"templates","occ","sessions","ledger","achievements","drafts"}'),
('if(a!=null&&!a.optBoolean("paused")&&!a.optBoolean("notified")){long remaining=', 'if(a!=null&&isFree(a)&&!a.optBoolean("paused")){n=Math.min(n,freeAnchor(a)+(a.optBoolean("freeWarned")?2:1)*Rules.FREE_HOUR);}else if(a!=null&&!isFree(a)&&!a.optBoolean("paused")&&!a.optBoolean("notified")){long remaining='),
('    void pause(){','''    static boolean isFree(JSONObject a){return a!=null&&a.optString("occ").isEmpty();}
    static long freeAnchor(JSONObject a){return a.optLong("freeConfirmedAt",a.optLong("began"));}
    int checkFree(long at){
        JSONObject a=active();if(!isFree(a)||a.optBoolean("paused"))return 0;
        int state=Rules.freeState(at,freeAnchor(a));
        if(state==2){long deadline=freeAnchor(a)+2*Rules.FREE_HOUR;
            JSONObject draft=new JSONObject();put(draft,"id",a.optString("id"));put(draft,"name",a.optString("name"));put(draft,"began",a.optLong("began"));put(draft,"at",deadline);put(draft,"seconds",Math.max(0,elapsed(a)-Math.max(0,at-deadline))/1000);
            arr("drafts").put(draft);root.remove("active");save();return 2;
        }
        if(state==1&&!a.optBoolean("freeWarned")){put(a,"freeWarned",true);save();return 1;}return 0;
    }
    boolean confirmFree(){checkFree(now());JSONObject a=active();if(!isFree(a))return false;put(a,"freeConfirmedAt",now());put(a,"freeWarned",false);save();return true;}
    JSONObject recoverDraft(String id,String name,long sec){
        if(sec<=0)return null;JSONArray drafts=arr("drafts");
        for(int i=0;i<drafts.length();i++){JSONObject d=drafts.optJSONObject(i);if(d==null||!id.equals(d.optString("id")))continue;
            JSONObject entry=new JSONObject();int xp=Rules.freeXp(sec,Rules.category(name)==2);
            put(entry,"id",id);put(entry,"name",name);put(entry,"began",d.optLong("began"));put(entry,"at",Math.min(d.optLong("at"),d.optLong("began")+sec*1000));put(entry,"seconds",sec);put(entry,"xp",xp);put(entry,"free",true);put(entry,"duration",0);put(entry,"manual",true);
            arr("sessions").put(entry);drafts.remove(i);addXp("Восстановлено: "+name,xp);unlock();save();return entry;
        }return null;
    }
    void deleteDraft(String id){JSONArray drafts=arr("drafts");for(int i=0;i<drafts.length();i++){JSONObject d=drafts.optJSONObject(i);if(d!=null&&id.equals(d.optString("id"))){drafts.remove(i);save();return;}}}
    void pause(){'''),
('put(a,"paused",false);put(a,"runWall",now());','put(a,"paused",false);if(isFree(a)){put(a,"freeConfirmedAt",now());put(a,"freeWarned",false);}put(a,"runWall",now());'),
('JSONObject finish(){JSONObject a=active();','JSONObject finish(){checkFree(now());JSONObject a=active();'),
('{"sessions","templates","occ"}','{"sessions","templates","occ","drafts"}'),
('if(Rules.category(x.optString("name"))!=2&&x.optLong("seconds")>=x.optInt("duration")*90L)','if(!x.optBoolean("free")&&x.optInt("duration")>0&&Rules.category(x.optString("name"))!=2&&x.optLong("seconds")>=x.optInt("duration")*90L)')
])
modify('Alarms.java',[
('static final int RING=81,DUE=82,END=83;','static final int RING=81,DUE=82,END=83,FREE=84;'),
(' static void changed(Context c){',''' static PendingIntent timerOpen(Context c){return PendingIntent.getActivity(c,5,new Intent(c,MainActivity.class).putExtra("freeTimer",true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_CLEAR_TOP|Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);}
 static PendingIntent timerConfirm(Context c){return PendingIntent.getBroadcast(c,6,new Intent(c,AlarmReceiver.class).setAction("confirmFree"),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);}
 static void freeNotice(Context c,int state){
     if(state==0)return;
     Notification.Builder b=base(c,SOFT,state==1?"Ты меня не наёбываешь?":"Секундомер остановлен",state==1?"Прошёл час. Подтверди, что ещё занимаешься.":"Нет ответа два часа. Занятие сохранено как черновик, без XP.").setContentIntent(timerOpen(c)).setAutoCancel(true);
     if(state==1)b.addAction(new Notification.Action.Builder(null,"Ещё занимаюсь",timerConfirm(c)).build()).setOngoing(true);
     notifySafe(c,FREE,b.build());
 }
 static void changed(Context c){''')
])
modify('AlarmReceiver.java',[
('if("silence".equals(intent.getAction()))','if("confirmFree".equals(intent.getAction())){int state=s.checkFree(Store.now());if(s.confirmFree())Alarms.nm(c).cancel(Alarms.FREE);else Alarms.freeNotice(c,state);Alarms.schedule(c);Alarms.update(c);return;}if("silence".equals(intent.getAction()))'),
('JSONObject a=s.active();if(a!=null&&!a.optBoolean("paused")','int freeState=s.checkFree(Store.now());Alarms.freeNotice(c,freeState);JSONObject a=s.active();if(a!=null&&!Store.isFree(a)&&!a.optBoolean("paused")')
])
modify('MainActivity.java',[
('boolean receiverRegistered=false;','boolean receiverRegistered=false;AlertDialog freeQuestion;boolean updateChecked=false;'),
('public void run(){if("timer".equals(page)','public void run(){checkFreeNow();if("timer".equals(page)'),
('clockSub.setText(left>0?', 'clockSub.setText(Store.isFree(a)?"Свободное занятие":left>0?'),
('s=new Store(MainActivity.this);if(!editing){if("ring"','s=new Store(MainActivity.this);checkFreeNow();if(!editing){if("ring"'),
('}else if(s.active()!=null&&"home".equals(page))page="timer";','}else if(i!=null&&i.getBooleanExtra("freeTimer",false)){page=s.active()!=null?"timer":"stats";i.removeExtra("freeTimer");}else if(s.active()!=null&&"home".equals(page))page="timer";'),
('h.removeCallbacks(tick);h.post(tick);}', 'h.removeCallbacks(tick);h.post(tick);if(!updateChecked){updateChecked=true;checkUpdate(false);}}'),
('super.onPause();}', 'if(freeQuestion!=null){freeQuestion.dismiss();freeQuestion=null;}super.onPause();}'),
('if(s.active()!=null)btn(body,"▶ Продолжить занятие",LIME,()->go("timer"));','if(s.active()!=null)btn(body,"▶ Продолжить занятие",LIME,()->go("timer"));if(s.arr("drafts").length()>0)btn(body,"Черновики занятий: "+s.arr("drafts").length(),CARD,()->go("stats"));'),
('EditText duration=edit(body,"План, мин","15",2);btn(body,"Начать",LIME,()->{String n=Rules.canonicalName(name.getText().toString(),new Store(this).names());int du=number(duration,1,720);if(n.isEmpty()||du<1){toast("Укажи название и продолжительность");return;}','btn(body,"СТАРТ",LIME,()->{String n=Rules.canonicalName(name.getText().toString(),new Store(this).names());if(n.isEmpty()){toast("Укажи название");return;}'),
('s.start(null,n,du,1);','s.start(null,n,0,1);'),
('sub(body,"План: "+a.optInt("duration")+" мин · минимум: "+a.optInt("minimum")+" мин");','sub(body,Store.isFree(a)?"Свободный секундомер":"План: "+a.optInt("duration")+" мин · минимум: "+a.optInt("minimum")+" мин");'),
('gap(body,30);btn(body,a.optBoolean("paused")?', 'gap(body,30);if(Store.isFree(a)&&!a.optBoolean("paused")){btn(body,"СТОП",LIME,this::finishSession);sub(body,"Через час проверю, занимаешься ли ты. Без ответа ещё час — черновик без XP.");return;}btn(body,a.optBoolean("paused")?'),
('Alarms.nm(this).cancel(Alarms.END);Alarms.changed(this);','Alarms.nm(this).cancel(Alarms.END);Alarms.nm(this).cancel(Alarms.FREE);Alarms.changed(this);'),
('title(body,"История занятий");','draftCards();title(body,"История занятий");'),
('sub(body,"ПИНДЕЛЬ 1.1-alpha · локально · без интернета");','btn(body,"Проверить обновления",CARD,()->checkUpdate(true));sub(body,"ПИНДЕЛЬ 1.3-alpha · данные локально");'),
('s.root=imported;JSONObject a=s.active();','s.root=imported;s.init();JSONObject a=s.active();'),
(' void validate(JSONObject j){',''' void checkFreeNow(){
     Store fresh=new Store(this);int state=fresh.checkFree(Store.now());if(state!=0){Alarms.freeNotice(this,state);Alarms.schedule(this);s=new Store(this);if(state==2){if(freeQuestion!=null){freeQuestion.dismiss();freeQuestion=null;}if("timer".equals(page))go("stats");toast("Занятие сохранено в черновиках, XP не начислены.");return;}}
     JSONObject a=fresh.active();if(!Store.isFree(a)||!a.optBoolean("freeWarned")||a.optBoolean("paused")){if(freeQuestion!=null){freeQuestion.dismiss();freeQuestion=null;}return;}
     if(editing||"ring".equals(page)||freeQuestion!=null||isFinishing()||isDestroyed())return;
     freeQuestion=new AlertDialog.Builder(this).setTitle("Ты меня не наёбываешь?").setMessage(a.optString("name")+" — прошло больше часа. Продолжаешь заниматься? Если не ответишь ещё час, время уйдёт в черновики без XP.").setPositiveButton("Ещё занимаюсь",(d,w)->{s=new Store(this);if(s.confirmFree())Alarms.nm(this).cancel(Alarms.FREE);Alarms.schedule(this);}).setNegativeButton("СТОП",(d,w)->finishSession()).create();
     freeQuestion.setOnDismissListener(d->freeQuestion=null);freeQuestion.show();
 }
 void draftCards(){title(body,"Неподтверждённые занятия");List<JSONObject> drafts=Store.list(s.arr("drafts"));if(drafts.isEmpty()){sub(body,"Черновиков нет.");return;}
     Collections.reverse(drafts);for(JSONObject d:drafts){LinearLayout c=panel(body);add(c,text(d.optString("name")+" · "+Rules.clock(d.optLong("seconds")),16,FG,true));sub(c,dateTime(d.optLong("began"))+" · 0 XP · не учтено");btn(c,"Исправить и засчитать",LIME,()->editDraft(d.optString("id")));btn(c,"Удалить черновик",CARD,()->new AlertDialog.Builder(this).setTitle("Удалить черновик?").setNegativeButton("Нет",null).setPositiveButton("Удалить",(x,y)->{s=new Store(this);s.deleteDraft(d.optString("id"));go("stats");}).show());}
 }
 void editDraft(String id){s=new Store(this);JSONObject d=s.get("drafts",id);if(d==null)return;editing=true;frame("Восстановить занятие",false);EditText n=activityName(body,d.optString("name"));EditText mins=edit(body,"Фактические минуты",String.valueOf(d.optLong("seconds")/60),2);sub(body,"Укажи реальное время, а не сколько проработал забытый секундомер.");btn(body,"Засчитать",LIME,()->{s=new Store(this);String name=Rules.canonicalName(n.getText().toString(),s.names());int m=number(mins,1,1440);if(name.isEmpty()||m<1){toast("Укажи название и минуты");return;}if(s.recoverDraft(id,name,m*60L)!=null)toast("Занятие и XP добавлены");go("stats");});btn(body,"Назад",CARD,()->go("stats"));}
 void checkUpdate(boolean manual){
     new Thread(()->{try{
        java.net.HttpURLConnection conn=(java.net.HttpURLConnection)new java.net.URL("https://api.github.com/repos/vladislavliub-stack/PINDEL/releases?per_page=20").openConnection();conn.setConnectTimeout(5000);conn.setReadTimeout(5000);conn.setRequestProperty("Accept","application/vnd.github+json");conn.setRequestProperty("User-Agent","PINDEL-Android");
        JSONArray releases;try(InputStream in=conn.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] buf=new byte[4096];int count;while((count=in.read(buf))!=-1){if(out.size()+count>2000000)throw new IOException("Response too large");out.write(buf,0,count);}releases=new JSONArray(out.toString("UTF-8"));}finally{conn.disconnect();}
        String installed=getPackageManager().getPackageInfo(getPackageName(),0).versionName;String best=installed,url="";
        for(JSONObject rel:Store.list(releases)){if(rel.optBoolean("draft"))continue;String tag=rel.optString("tag_name");if(!tag.matches("v[0-9]+[.][0-9]+(-alpha)?"))continue;String v=tag.substring(1);if(compareVersion(v,best)<=0)continue;for(JSONObject asset:Store.list(rel.optJSONArray("assets"))){String u=asset.optString("browser_download_url");if(asset.optString("name").endsWith(".apk")&&u.startsWith("https://github.com/vladislavliub-stack/PINDEL/releases/download/")){best=v;url=u;break;}}}
        final String version=best,link=url;runOnUiThread(()->{if(isFinishing()||isDestroyed())return;if(link.isEmpty()){if(manual)toast("Установлена последняя версия");return;}if(!manual&&(editing||"ring".equals(page)||freeQuestion!=null)){updateChecked=false;return;}new AlertDialog.Builder(this).setTitle("Доступна новая версия "+version).setMessage("Скачай APK и установи поверх текущего ПИНДЕЛЯ. Данные сохранятся при совпадении подписи.").setNegativeButton("Позже",null).setPositiveButton("Скачать",(d,w)->{try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(link)));}catch(Exception e){toast("Не удалось открыть ссылку");}}).show();});
     }catch(Exception e){if(manual)runOnUiThread(()->toast("Не удалось проверить обновления. Проверь интернет."));}}).start();
 }
 static int compareVersion(String a,String b){String[] x=a.replace("-alpha","").split("[.]"),y=b.replace("-alpha","").split("[.]");for(int i=0;i<Math.max(x.length,y.length);i++){int p=i<x.length?Integer.parseInt(x[i]):0,q=i<y.length?Integer.parseInt(y[i]):0;if(p!=q)return Integer.compare(p,q);}return 0;}
 void validate(JSONObject j){''')
])
p=Path('app/src/main/AndroidManifest.xml');s=p.read_text();p.write_text(s.replace('<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>','<uses-permission android:name="android.permission.INTERNET"/>\n    <uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>'))
p=Path('app/build.gradle');s=p.read_text();assert 'versionCode 2;' in s;p.write_text(s.replace('versionCode 2;','versionCode 4;').replace("versionName '1.1-alpha'","versionName '1.3-alpha'"))
p=Path('tests/RulesTest.java');s=p.read_text();s=s.replace('System.out.println("34 rule checks: OK");','eq(Rules.freeState(3599999L,0),0);eq(Rules.freeState(3600000L,0),1);eq(Rules.freeState(7199999L,0),1);eq(Rules.freeState(7200000L,0),2);eq(Rules.freeState(7200000L,3600000L),1);eq(Rules.freeXp(1800,false),30);eq(Rules.freeXp(7200,true),60);System.out.println("41 rule checks: OK");');p.write_text(s)
