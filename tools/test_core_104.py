"""Compile real production paths against local fixtures. Does not start Minecraft."""
from pathlib import Path
import argparse, json, subprocess

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--baseline',action='store_true')
p.add_argument('--baseline-source',type=Path,default=ROOT/'build/optimization-1.8.2/baseline/java')
p.add_argument('--source',type=Path,help='production source root to test (default: src/main/java)')
args=p.parse_args()
variant='baseline' if args.baseline else 'candidate'
source=args.source or (args.baseline_source if args.baseline else ROOT/'src/main/java')
out=ROOT/f'build/fixtures-{variant}'
out.mkdir(parents=True,exist_ok=True)
stubs={
'net/minecraft/core/Holder.java':'''package net.minecraft.core; public record Holder<T>(T value) {}''',
'net/minecraft/resources/ResourceLocation.java':'''package net.minecraft.resources; public record ResourceLocation(String namespace,String path) { public static ResourceLocation fromNamespaceAndPath(String n,String p){return new ResourceLocation(n,p);} }''',
'net/minecraft/world/entity/ai/attributes/Attribute.java':'''package net.minecraft.world.entity.ai.attributes; public record Attribute(String key) {}''',
'net/minecraft/world/entity/ai/attributes/AttributeModifier.java':'''package net.minecraft.world.entity.ai.attributes; import net.minecraft.resources.ResourceLocation; public record AttributeModifier(ResourceLocation id,double amount,Operation operation) { public enum Operation {ADD_VALUE,ADD_MULTIPLIED_TOTAL} }''',
'net/minecraft/world/entity/ai/attributes/AttributeInstance.java':'''package net.minecraft.world.entity.ai.attributes;
import java.util.*; import net.minecraft.resources.ResourceLocation;
public class AttributeInstance {
 public static int adds,removes; public final Map<ResourceLocation,AttributeModifier> mods=new HashMap<>();
 public AttributeModifier getModifier(ResourceLocation id){return mods.get(id);}
 public void removeModifier(ResourceLocation id){if(mods.remove(id)!=null)removes++;}
 public void addOrUpdateTransientModifier(AttributeModifier m){mods.put(m.id(),m);adds++;}
}''',
'net/minecraft/world/level/Level.java':'''package net.minecraft.world.level; public class Level { public boolean client; public boolean isClientSide(){return client;} }''',
'net/minecraft/world/entity/player/Player.java':'''package net.minecraft.world.entity.player;
import java.util.*; import net.minecraft.core.Holder; import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.level.Level; import net.minecraft.nbt.CompoundTag;
public class Player {
 public final Level level=new Level(); public final Map<String,AttributeInstance> attributes=new HashMap<>();
 public final Map<String,Double> runAttrs=new LinkedHashMap<>(); public final CompoundTag nbt=new CompoundTag();
 public UUID uuid=UUID.randomUUID(); public Level level(){return level;}
 public AttributeInstance getAttribute(Holder<Attribute> a){return attributes.get(a.value().key());}
 public CompoundTag getPersistentData(){return nbt;} public UUID getUUID(){return uuid;}
}''',
'net/minecraft/server/level/ServerPlayer.java':'''package net.minecraft.server.level;
import net.minecraft.world.entity.player.Player; import net.minecraft.util.RandomSource; import net.minecraft.network.chat.Component;
public class ServerPlayer extends Player {
 public boolean opened=true;public double pool,zhuan=1;public int draws,offerDraw,prompts,packets;
 public net.guzhenren.network.GuzhenrenModVariables.PlayerVariables getData(Object key){return new net.guzhenren.network.GuzhenrenModVariables.PlayerVariables();}
 public String offer="";public final java.util.List<String> history=new java.util.ArrayList<>();
 public RandomSource getRandom(){return new RandomSource();} public void displayClientMessage(Component c,boolean actionbar){}
}''',
'net/minecraft/util/RandomSource.java':'''package net.minecraft.util; public class RandomSource {public int nextInt(int bound){return 0;} }''',
'net/minecraft/network/chat/Component.java':'''package net.minecraft.network.chat; public record Component(String text){public static Component literal(String t){return new Component(t);} }''',
'net/guzhenren/daotu/DaotuMod.java':'''package net.guzhenren.daotu; public class DaotuMod {public static final String MODID="daotu";public static final Log LOGGER=new Log();public static class Log {public void warn(String m,Object...args){} } }''',
'net/guzhenren/daotu/DaotuRun.java':'''package net.guzhenren.daotu;
import java.util.*;import net.minecraft.world.entity.player.Player;import net.minecraft.server.level.ServerPlayer;
public class DaotuRun {
 public static double attr(Player p,String k){return p.runAttrs.getOrDefault(k,0.0);}public static void setAttr(Player p,String k,double v){p.runAttrs.put(k,v);}
 public static Map<String,Double> attrs(Player p){return new LinkedHashMap<>(p.runAttrs);}
 public static double zhuanshu(ServerPlayer p){return p.zhuan;}public static int draws(ServerPlayer p){return p.draws;}
 public static String offer(ServerPlayer p){return p.offer;}public static int offerDraw(ServerPlayer p){return p.offerDraw;}
 public static double pool(ServerPlayer p){return p.pool;}public static double thresholdOf(ServerPlayer p){return 144;}
 public static void setPool(ServerPlayer p,double v){p.pool=v;}public static void setDraws(ServerPlayer p,int v){p.draws=v;}
 public static void setOffer(ServerPlayer p,int d,String s){p.offerDraw=d;p.offer=s;}public static void clearOffer(ServerPlayer p){p.offer="";p.offerDraw=0;}
 public static void addHistory(ServerPlayer p,String s){p.history.add(s);}
}''',
'net/guzhenren/daotu/DaotuOpening.java':'''package net.guzhenren.daotu;import net.minecraft.server.level.ServerPlayer;public class DaotuOpening {public static boolean hasOpenedQiao(ServerPlayer p){return p.opened;} }''',
'net/guzhenren/daotu/DaotuNet.java':'''package net.guzhenren.daotu;import net.minecraft.server.level.ServerPlayer;public class DaotuNet {public static void promptChoice(ServerPlayer p){p.prompts++;p.packets++;}public static void sendState(ServerPlayer p){p.packets++;} }''',
'net/guzhenren/daotu/DaotuAttributes.java':'''package net.guzhenren.daotu;import net.minecraft.world.entity.player.Player;public class DaotuAttributes {public static void sync(Player p){DaotuRunAttributes.apply(p);} }''',
'net/guzhenren/daotu/DaotuDrawTable.java':'''package net.guzhenren.daotu;import java.util.*;import net.minecraft.server.level.ServerPlayer;import net.minecraft.util.RandomSource;
public class DaotuDrawTable {public static final double KNOCKBACK_CAP=1,SPEED_CAP=1,ATTACK_SPEED_CAP=2,HEALTH_CAP=10,SCALE_CAP=3,STEP_CAP=3;
public record Candidate(String key,String label,double amount,boolean percent){}
public static List<Candidate> candidates(ServerPlayer p,int n,RandomSource r){return List.of(new Candidate("attack_damage","力量",.1,true));}}
''',
'net/guzhenren/daotu/DaotuSpecial.java':'''package net.guzhenren.daotu;import java.util.*;import net.minecraft.server.level.ServerPlayer;import net.minecraft.util.RandomSource;
public class DaotuSpecial {public static boolean isSpecial(String k){return k.startsWith("special:");}public static String labelOf(String k){return k;}public static void grant(ServerPlayer p,String k,double a){p.runAttrs.put(k,a);} public static List<DaotuDrawTable.Candidate> candidates(ServerPlayer p,int n,RandomSource r){return List.of(new DaotuDrawTable.Candidate("special:daohen:jiandao","道痕",10,false));}}
''',
'net/minecraft/nbt/Tag.java':'''package net.minecraft.nbt;public interface Tag {int TAG_BYTE=1,TAG_COMPOUND=10,TAG_LIST=9,TAG_STRING=8,TAG_INT=3,TAG_LONG=4,TAG_DOUBLE=6;}''',
'net/minecraft/nbt/StringTag.java':'''package net.minecraft.nbt;public record StringTag(String value) implements Tag {public static StringTag valueOf(String s){return new StringTag(s);}}''',
'net/minecraft/nbt/ListTag.java':'''package net.minecraft.nbt;public class ListTag extends java.util.ArrayList<StringTag> implements Tag {public String getString(int i){return get(i).value();}}''',
'net/minecraft/nbt/CompoundTag.java':'''package net.minecraft.nbt;import java.util.*;
public class CompoundTag implements Tag {
 public static int listReads;private final Map<String,Object> values=new HashMap<>();
 public boolean contains(String k,int t){Object v=values.get(k);return switch(t){case 1->v instanceof Boolean;case 10->v instanceof CompoundTag;case 9->v instanceof ListTag;case 8->v instanceof String;case 3->v instanceof Integer;case 4->v instanceof Long;case 6->v instanceof Double;default->false;};}
 public CompoundTag getCompound(String k){return values.get(k) instanceof CompoundTag t?t:new CompoundTag();}
 public ListTag getList(String k,int type){listReads++;return values.get(k) instanceof ListTag t?t:new ListTag();}
 public int getInt(String k){return values.get(k) instanceof Number n?n.intValue():0;}
 public long getLong(String k){return values.get(k) instanceof Number n?n.longValue():0;}
 public double getDouble(String k){return values.get(k) instanceof Number n?n.doubleValue():0;}
 public String getString(String k){return values.get(k) instanceof String s?s:"";}
 public boolean getBoolean(String k){return Boolean.TRUE.equals(values.get(k));} public void putBoolean(String k,boolean v){values.put(k,v);} public void remove(String k){values.remove(k);} public boolean contains(String k){return values.containsKey(k);}
 public void put(String k,Tag t){values.put(k,t);}public void putString(String k,String v){values.put(k,v);}
 public void putInt(String k,int v){values.put(k,v);}public void putLong(String k,long v){values.put(k,v);}public void putDouble(String k,double v){values.put(k,v);}
 public Set<String> getAllKeys(){return values.keySet();}
 public CompoundTag copy(){CompoundTag c=new CompoundTag();values.forEach((k,v)->{if(v instanceof CompoundTag t)c.values.put(k,t.copy());else if(v instanceof ListTag l){ListTag n=new ListTag();n.addAll(l);c.values.put(k,n);}else c.values.put(k,v);});return c;}
 @Override public boolean equals(Object v){return v instanceof CompoundTag t&&values.equals(t.values);}@Override public int hashCode(){return values.hashCode();}
}'''
}
keys=['attack_damage','max_health','movement_speed','attack_speed','armor_toughness','max_absorption','knockback_resistance','fall_damage_multiplier','luck','safe_fall_distance','attack_knockback','oxygen_bonus','step_height','scale']
stubs['net/minecraft/world/entity/ai/attributes/Attributes.java']='package net.minecraft.world.entity.ai.attributes;import net.minecraft.core.Holder;public class Attributes {'+''.join(f'public static final Holder<Attribute> {k.upper()}=new Holder<>(new Attribute("{k}"));' for k in keys)+'}'
stubs['net/guzhenren/network/GuzhenrenModVariables.java']='package net.guzhenren.network; public class GuzhenrenModVariables {public static final Object PLAYER_VARIABLES=new Object(); public static class PlayerVariables {public double zhuanshu=1;}}'
paths=[]
for name,text in stubs.items():
    path=out/'stubs'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8');paths.append(path)
real=['DaotuRunAttributes.java','DaotuDraw.java','chronicle/NbtChronicleRepository.java','chronicle/ChronicleModels.java','chronicle/ChronicleTables.java','chronicle/ChronicleRepository.java','chronicle/ChronicleModule.java','chronicle/FactionJournalModule.java','chronicle/MeritArchiveModule.java','chronicle/ReputationJournalModule.java']
paths += [source/'net/guzhenren/daotu'/name for name in real]
paths.append(ROOT/'src/fixtureTest/java/net/guzhenren/daotu/OptimizationRegression.java')
classes=out/'classes';classes.mkdir(exist_ok=True)
jdk=Path(r'C:\Users\ADMIN\.jdks\temurin-21\bin')
compile=subprocess.run([str(jdk/'javac.exe'),'-encoding','UTF-8','-proc:none','-d',str(classes),*map(str,paths)],capture_output=True,text=True,encoding='utf-8',errors='replace')
if compile.returncode: raise SystemExit(compile.stdout+compile.stderr)
run=subprocess.run([str(jdk/'java.exe'),'-Dfile.encoding=UTF-8','-cp',str(classes),'net.guzhenren.daotu.OptimizationRegression',variant],capture_output=True,text=True,encoding='utf-8',errors='replace')
(out/'result.txt').write_text(run.stdout+run.stderr,encoding='utf-8')
print(run.stdout+run.stderr,end='')
if run.returncode: raise SystemExit(run.returncode)

# Exercise the actual run ledger, trial service, and migration against a separate
# lightweight platform fixture, rather than the draw benchmark's fake ledger.
flow_stubs = dict(stubs)
flow_stubs.pop('net/guzhenren/daotu/DaotuRun.java')
flow_stubs['net/guzhenren/network/GuzhenrenModVariables.java'] = '''package net.guzhenren.network; public class GuzhenrenModVariables { public static final Object PLAYER_VARIABLES=new Object(); public static class PlayerVariables { public double zhuanshu=1; } }'''
flow_stubs['net/minecraft/world/entity/LivingEntity.java'] = '''package net.minecraft.world.entity; public class LivingEntity {}'''
flow_stubs['net/minecraft/world/entity/monster/Monster.java'] = '''package net.minecraft.world.entity.monster; public class Monster extends net.minecraft.world.entity.LivingEntity {}'''
flow_stubs['net/guzhenren/daotu/DaotuGrowthApply.java'] = '''package net.guzhenren.daotu; public class DaotuGrowthApply {public static void refreshTitles(net.minecraft.world.entity.player.Player p) {}}'''
flow_stubs['net/guzhenren/daotu/DaotuDraw.java'] = '''package net.guzhenren.daotu; import net.minecraft.server.level.ServerPlayer; public class DaotuDraw {public static int capOf(double z){return 100;} public static void drawAll(ServerPlayer p){} public static void replayForMigration(ServerPlayer p,int n){for(int i=0;i<n;i++)DaotuRun.setDraws(p,DaotuRun.draws(p)+1);}}'''
flow_stubs['net/guzhenren/daotu/DaotuAttributes.java'] = '''package net.guzhenren.daotu; public class DaotuAttributes {public static void sync(net.minecraft.world.entity.player.Player p){}}'''
flow_dir=out/'flow'; flow_dir.mkdir(exist_ok=True)
flow_paths=[]
for name, content in flow_stubs.items():
    path=flow_dir/'stubs'/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_text(content,encoding='utf-8'); flow_paths.append(path)
for name in ['DaotuData.java','DaotuRun.java','DaotuTrial.java','DaotuTrialService.java','DaotuMigrate.java']:
    flow_paths.append(source/'net/guzhenren/daotu'/name)
flow_paths.append(ROOT/'src/fixtureTest/java/net/guzhenren/daotu/ProgressionRegression.java')
flow_classes=flow_dir/'classes'; flow_classes.mkdir(exist_ok=True)
compile=subprocess.run([str(jdk/'javac.exe'),'-encoding','UTF-8','-proc:none','-d',str(flow_classes),*map(str,flow_paths)],capture_output=True,text=True,encoding='utf-8',errors='replace')
if compile.returncode: raise SystemExit(compile.stdout+compile.stderr)
run=subprocess.run([str(jdk/'java.exe'),'-Dfile.encoding=UTF-8','-cp',str(flow_classes),'net.guzhenren.daotu.ProgressionRegression'],capture_output=True,text=True,encoding='utf-8',errors='replace')
print(run.stdout+run.stderr,end='')
if run.returncode: raise SystemExit(run.returncode)
