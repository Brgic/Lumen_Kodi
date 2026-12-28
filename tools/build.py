#!/usr/bin/env python3
"""Baut skin.lumen aus Kodis Standard-Skin Estuary.  build.py <estuary> <ziel> <Lumen-Logo.png>"""
import sys,os,re,shutil,subprocess,glob
SRC,DST,MARK=sys.argv[1:4];HERE=os.path.dirname(os.path.abspath(__file__))
for e in(os.listdir(DST) if os.path.isdir(DST) else []):
    p=DST+'/'+e; shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
shutil.copytree(SRC,DST,dirs_exist_ok=True)
for d in('themes','resources'): shutil.rmtree(f'{DST}/{d}')
for f in glob.glob(DST+'/colors/*.xml'): os.remove(f)
os.remove(DST+'/changelog.txt')
subprocess.check_call([sys.executable,HERE+'/textures.py',DST])
shutil.copy(MARK,DST+'/media/lumen/mark.png')
shutil.copy(HERE+'/OFL.txt',DST+'/fonts/lumen_font_license.txt')
X=DST+'/xml/'
rd=lambda f:open(X+f,encoding='utf-8').read()
def wr(f,s): open(X+f,'w',encoding='utf-8').write(s)
def sub(s,a,b,n=1):
    assert s.count(a)>=1,('fehlt',a[:90]);return s.replace(a,b) if n==0 else s.replace(a,b,n)
# ---------- alle Fenster ----------
FO=r'(lists/focus|buttons/roundbutton-fo|colors/grey|buttons/thumbnail_focused|osd/fullscreen/buttons/button-fo|buttons/dialogbutton-fo|buttons/button-fo)\.png'
BORD={'lists/focus':22,'colors/grey':18,'buttons/thumbnail_focused':18,'buttons/dialogbutton-fo':34,'buttons/button-fo':34}
def fo(m):
    tag,attr,tex=m[1],m[2],m[3]
    alt='button_alt_focus' in attr
    attr=re.sub(r'\s*colordiffuse="button_(alt_)?focus"','',attr)
    if tex in BORD: attr=re.sub(r'\s*border="[^"]*"','',attr)+f' border="{BORD[tex]}"'
    attr+=' colordiffuse="80FFFFFF"' if alt else ' colordiffuse="focus_tint"'
    if tex=='colors/grey': tex='lumen/tile-focus'
    return f'<{tag}{attr}>{tex}.png<'
for p in glob.glob(X+'*.xml'):
    f=os.path.basename(p);s=rd(f)
    s=re.sub(r'<(\w+)([^<>]*)>'+FO+'<',fo,s)
    s=re.sub(r'(<\w+)([^<>]*)>dialogs/dialog-bg-nobo\.png<',lambda m:m[1]+re.sub(r'\s*border="\d+"','',m[2])+' border="18">dialogs/dialog-bg-nobo.png<' if m[1]!='<value' else m[0],s)
    s=re.sub(r'border="2[12]"(>dialogs/dialog-bg\.png)',r'border="35"\1',s)
    s=re.sub(r'border="\d+"(>buttons/(?:dialog)?button(?:-alt)?-nofo\.png)',r'border="34"\1',s)
    s=re.sub(r'(<bordertexture border=)"21"([^>]*>overlays/shadow\.png)',r'\1"35"\2',s)
    s=re.sub(r'<texture([^>]*)colordiffuse="button_focus"([^>]*>dialogs/separator-grey\.png)',r'<texture\1colordiffuse="26FFFFFF"\2',s)
    s=s.replace('<textcolor>button_focus</textcolor>','<textcolor>soft</textcolor>')
    s=re.sub(r'<texture colordiffuse="dialog_tint">colors/white\.png','<texture colordiffuse="dialog_tint" border="26">lumen/dialog.png',s)
    s=re.sub(r'(<texture(?: [^>]*)?)>\$INFO\[ListItem\.Art\(poster\)\]',r'\1 diffuse="lumen/mask-poster.png">$INFO[ListItem.Art(poster)]',s) if f=='View_54_InfoWall.xml' else s
    wr(f,s)
s=rd('Defaults.xml')
s=re.sub(r'<(textureradioon(?:no)?focus)>',r'<\1 colordiffuse="button_focus">',s);wr('Defaults.xml',s)
# ---------- gemeinsame Bausteine ----------
s=rd('Includes.xml')
a=s.index('\t<include name="ColoredBackgroundImages">');b=s.index('\t<include name="DefaultBackground">')
s=s[:a]+'''\t<include name="ColoredBackgroundImages">
		<control type="image">
			<depth>DepthBackground</depth>
			<include>FullScreenDimensions</include>
			<aspectratio>scale</aspectratio>
			<texture fallback="special://skin/extras/backgrounds/lumen0.jpg">$INFO[Skin.String(lumen_background),special://skin/extras/backgrounds/lumen,.jpg]</texture>
		</control>
		<control type="group">
			<depth>DepthBackground</depth>
			<visible>!String.IsEmpty(Skin.String(lumen_image))</visible>
			<control type="image">
				<include>FullScreenDimensions</include>
				<aspectratio>scale</aspectratio>
				<texture background="true">$INFO[Skin.String(lumen_image)]</texture>
			</control>
			<control type="image">
				<include>FullScreenDimensions</include>
				<texture colordiffuse="A6FFFFFF">colors/black.png</texture>
			</control>
		</control>
	</include>
'''+s[b:]
s=sub(s,'<texture colordiffuse="button_focus" border="2">colors/white70.png</texture>','<texture />')       # Dialogkopf ohne Farbbalken
i=s.index('<include name="TopBar">');h,t=s[:i],s[i:]
t=sub(t,'<definition>','<param name="side">40</param>\n\t\t<param name="clock_top">0</param>\n\t\t<param name="status_top">70</param>\n\t\t<definition>')
t=sub(t,'<right>20</right>','<right>$PARAM[side]</right>');t=sub(t,'<right>10</right>','<right>$PARAM[side]</right>')
i=t.index('<top>0</top>\n\t\t\t\t\t<align>right</align>');t=t[:i]+'<top>$PARAM[clock_top]</top>'+t[i+12:]
t=sub(t,'<top>70</top>\n\t\t\t\t\t<width>800</width>','<top>$PARAM[status_top]</top>\n\t\t\t\t\t<width>800</width>')
s=h+t
s=s.replace('special://xbmc/media/vendor_icon.png','dialogs/close.png').replace('colordiffuse="EEFFFFFF">dialogs/close.png','colordiffuse="99FFFFFF">dialogs/close.png')
wr('Includes.xml',s)
# Plakate, Cover und Vorschaubilder mit runden Ecken
s=rd('View_54_InfoWall.xml')
def block(s,name,fn):
    i=s.index(f'<include name="{name}">');j=s.index('\n\t</include>',i);return s[:i]+fn(s[i:j])+s[j:]
thumb='<texture fallback="$PARAM[fallback_image]" background="true">'
s=block(s,'InfoWallMusicLayout',lambda t:sub(sub(t,thumb,thumb[:-1]+' diffuse="lumen/mask-square.png">'),'<aspectratio>keep</aspectratio>','<aspectratio>scale</aspectratio>'))
s=block(s,'InfoWallEpisodeLayout',lambda t:sub(t,thumb,thumb[:-1]+' diffuse="lumen/mask-thumb.png">'))
s=block(s,'InfoWallMovieLayout',lambda t:sub(t,'<texture colordiffuse="CCFFFFFF">overlays/overlayfade.png','<texture>lumen/posterfade.png'))
s=sub(s,'<viewtype label="31101">icon<','<viewtype label="31101">list<')   # Plakatwand als Standardansicht
wr('View_54_InfoWall.xml',s)
# ---------- Startbildschirm ----------
s=rd('Includes_Home.xml')
s=sub(s,'<height>100%</height>','<top>60</top>\n\t\t<height>950</height>');s=sub(s,'<itemgap>-160</itemgap>','<itemgap>-100</itemgap>')
s=re.sub(r'(\n\t{4}<top>)(80|90|105|110|115|120)(</top>)',lambda m:m[1]+str(int(m[2])-60)+m[3],s);s=sub(s,'<onup>20000</onup>','<onup>9000</onup>');s=sub(s,'<ondown>20001</ondown>','<ondown>noop</ondown>')
s=block(s,'CategoryLabel',lambda t:sub(sub(t,'<left>55</left>','<left>88</left>'),'<shadowcolor>','<font>font27</font>\n\t\t\t\t<textcolor>soft</textcolor>\n\t\t\t\t<shadowcolor>'))
s=block(s,'WidgetListPoster',lambda t:sub(t,'<left>68</left>','<left>53</left>',0))
V='Integer.IsGreater(Container($PARAM[list_id]).NumItems,0) | Container($PARAM[list_id]).IsUpdating'
s=block(s,'WidgetListPoster',lambda t:sub(sub(t,f'<visible>{V}</visible>','<visible>$PARAM[list_visible]</visible>'),'<param name="browse_mode">auto</param>',f'<param name="browse_mode">auto</param>\n\t\t<param name="list_visible">{V}</param>'))
s=block(s,'WidgetListCommon',lambda t:sub(sub(t,'<onleft>9000</onleft>','<onleft>noop</onleft>'),'<onback>SetFocus($PARAM[list_id],0,absolute)</onback>','<onback>SetFocus(9000)</onback>'))
s=block(s,'ImageWidget',lambda t:sub(sub(sub(t,'<top>0</top>\n\t\t\t\t\t<bottom>0</bottom>','<top>90</top>\n\t\t\t\t\t<height>380</height>'),'<left>50</left>','<left>300</left>'),'<right>50</right>','<right>328</right>'))
wr('Includes_Home.xml',s)
s=rd('Home.xml')
a=s.index('\t\t<control type="button" id="20000">');b=s.index('\t\t<include>DefaultBackground</include>');s=s[:a]+s[b:]
a=s.index('\t\t\t\t<left>462</left>');b=s.index('<control type="group" id="5000">')
s=s[:a]+'''\t\t\t\t<left>28</left>
				<right>0</right>
				<top>500</top>
				<height>1010</height>
				<animation effect="slide" end="0,-430" time="380" tween="cubic" easing="out" reversible="true" condition="ControlGroup(2000).HasFocus">Conditional</animation>
				<animation effect="fade" start="100" end="55" time="250" condition="!ControlGroup(2000).HasFocus">Conditional</animation>
				<include>OpenClose_Fade</include>
				'''+s[b:]
s=s.replace('<onleft>9000</onleft>','<onleft>noop</onleft>').replace('<onright>9000</onright>','<onright>noop</onright>')
a=s.index('\t\t\t<control type="group">\n\t\t\t\t<depth>DepthContentPanel</depth>\n\t\t\t\t<include>OpenClose_Left</include>')
b=s.index('\t\t\t\t\t<content>\n\t\t\t\t\t\t<item>\n\t\t\t\t\t\t\t<label>$LOCALIZE[342]</label>');c=s.index('\t\t\t\t\t</content>',b)
items=s[b:c]
def tile(foc):
    r=f'''					<{'focusedlayout' if foc else 'itemlayout'} width="288" height="190">
						<control type="group">
							<left>19</left>
							<top>24</top>
							<width>250</width>
							<height>140</height>
'''
    if foc: r+='''							<animation effect="zoom" start="100" end="105" center="125,70" time="200" tween="quadratic" easing="out" reversible="true" condition="Control.HasFocus(9000)">Conditional</animation>
'''
    r+='''							<control type="image">
								<width>250</width>
								<height>140</height>
								<texture border="18">lumen/tile.png</texture>
							</control>
'''
    if foc: r+='''							<control type="image">
								<width>250</width>
								<height>140</height>
								<texture border="18" colordiffuse="focus_tint">lumen/tile-focus.png</texture>
								<visible>Control.HasFocus(9000)</visible>
								<animation effect="fade" time="160">VisibleChange</animation>
							</control>
							<control type="image">
								<left>107</left>
								<top>116</top>
								<width>36</width>
								<height>5</height>
								<texture border="3" colordiffuse="button_focus">lumen/bar.png</texture>
							</control>
'''
    r+=f'''							<control type="textbox">
								<left>14</left>
								<top>14</top>
								<width>222</width>
								<height>112</height>
								<align>center</align>
								<aligny>center</aligny>
								<font>{'font_tile_focus' if foc else 'font_tile'}</font>
								<label>$INFO[ListItem.Label]</label>
							</control>
						</control>
					</{'focusedlayout' if foc else 'itemlayout'}>
'''
    return r
def pill(i,on,label,vis='true'): return f'''					<include content="LumenPill">
						<param name="control_id" value="{i}" />
						<param name="onclick" value="{on}" />
						<param name="label" value="$LOCALIZE[{label}]" />
						<param name="visible" value="{vis}" />
					</include>
'''
new='''			<control type="group">
				<depth>DepthContentPanel</depth>
				<include>OpenClose_Fade</include>
				<animation effect="slide" end="0,-430" time="380" tween="cubic" easing="out" reversible="true" condition="ControlGroup(2000).HasFocus">Conditional</animation>
				<animation effect="fade" start="100" end="0" time="220" condition="ControlGroup(2000).HasFocus">Conditional</animation>
				<control type="grouplist" id="700">
					<orientation>horizontal</orientation>
					<itemgap>22</itemgap>
					<left>116</left>
					<top>226</top>
					<width>1690</width>
					<height>80</height>
					<onup>noop</onup>
					<ondown>9000</ondown>
					<usecontrolcoords>true</usecontrolcoords>
'''+pill(803,'Fullscreen',31000,'Player.HasMedia + !Player.IsRemote')+pill(805,'ActivateWindow(playercontrols)',31000,'Player.HasMedia + Player.IsRemote + !Player.HasAudio')+pill(801,'ActivateWindow(1107)',137)+pill(802,'ActivateWindow(settings)',5)+pill(804,'ActivateWindow(shutdownmenu)',33060)+pill(806,'RunScript(special://skin/scripts/lumen.py,edit)',31724,'!Skin.HasSetting(lumen_no_editpill)')+'''				</control>
				<control type="list" id="9000">
					<left>97</left>
					<top>316</top>
					<width>1823</width>
					<height>190</height>
					<orientation>horizontal</orientation>
					<onleft>9000</onleft>
					<onright>9000</onright>
					<onup>700</onup>
					<onfocus>ClearProperty(listposition,home)</onfocus>
					<ondown>SetFocus($INFO[Container(9000).ListItem.Property(menu_id)])</ondown>
					<scrolltime tween="cubic" easing="out">380</scrolltime>
'''+tile(True)+tile(False)+items+'''					</content>
				</control>
			</control>
'''
d=s.index('\t\t\t<include>BottomBar</include>',c)
s=s[:a]+new+s[d:].replace('\t\t\t<include>BottomBar</include>\n','',1)
a=s.index('\t\t\t\t<include condition="!Skin.HasSetting(hide_mediaflags)" content="MediaFlags">');b=s.index('</include>',a)+11
s=s[:a]+s[b:]
s=sub(s,'<top>102</top>','<top>42</top>')
i=s.index('<control type="panel" id="14100">');j=s.index('</content>',i)
s=s[:i]+s[i:j].replace('<left>65</left>\n\t\t\t\t\t\t<top>0</top>','<left>68</left>\n\t\t\t\t\t\t<top>60</top>').replace('<bottom>0</bottom>','<height>950</height>').replace('<onup>14100','<onup>9000').replace('<top>130</top>','<top>24</top>').replace('center="170,320"','center="158,215"')+s[j:]
s=sub(s,'<titlecolor>button_focus</titlecolor>','<titlecolor>soft</titlecolor>').replace('<headlinecolor>FFC0C0C0','<headlinecolor>FFA3A6AD')
s=sub(s,'<param name="breadcrumbs_label" value="" />','<param name="breadcrumbs_label" value="" />\n\t\t\t\t<param name="side" value="112" />\n\t\t\t\t<param name="clock_top" value="36" />\n\t\t\t\t<param name="status_top" value="104" />\n\t\t\t\t<param name="sublabel" value="" />')
a=s.index('\t\t\t\t<top>30</top>\n\t\t\t\t<left>90</left>');b=s.index('\t\t\t</control>\n\t\t</control>\n\t</controls>')
s=s[:a]+'''				<top>48</top>
				<left>116</left>
				<control type="image">
					<width>58</width>
					<height>58</height>
					<texture>lumen/mark.png</texture>
				</control>
				<control type="label">
					<left>78</left>
					<width>500</width>
					<height>58</height>
					<aligny>center</aligny>
					<font>font_brand</font>
					<label>Lumen</label>
				</control>
'''+s[b:]
# Menü: Standard-Kacheln, solange nichts geändert wurde, sonst die 20 Plätze aus dem Editor
RUN='RunScript(special://skin/scripts/lumen.py,'
i=s.index('id="9000"');a=s.index('<content>',i);b=s.index('</content>',a)
old=s[a:b].replace('<visible>','<visible>!Skin.HasSetting(lm.set) + ')
clicks={m:re.findall(r'<onclick condition="([^"]*)">([^<]*)</onclick>',s[s.rindex('<item>',0,s.index(f'<property name="id">{m}<',a)):s.index(f'<property name="id">{m}<',a)]) for m in('movies','tvshows','weather')}
slots=''
for n in range(1,21):
    S=lambda f:f'Skin.String(lm.{n}.{f})'
    slots+=f"""<item>
							<label>$INFO[{S('label')}]</label>
"""
    for m,c in clicks.items():
        for cond,act in c: slots+=f"""							<onclick condition="String.IsEqual({S('id')},{m}) + {cond}">{act}</onclick>
"""
    slots+=f"""							<onclick condition="!String.IsEmpty({S('action')})">$INFO[{S('action')}]</onclick>
							<property name="menu_id">$INFO[{S('menu')}]</property>
							<property name="id">$INFO[{S('id')}]</property>
							<property name="widget">$INFO[{S('widget')}]</property>
							<property name="target">$INFO[{S('target')}]</property>
							<visible>Skin.HasSetting(lm.set) + !String.IsEmpty({S('id')}) + [!String.IsEqual({S('id')},disc) | System.HasMediaDVD] + [!String.IsEqual({S('id')},games) | System.GetBool(gamesgeneral.enable)]</visible>
						</item>
						"""
s=s[:a]+old+slots+s[b:]
s=sub(s,'				<control type="group" id="5000">',"""				<control type="group" id="18000">
					<visible>String.IsEqual(Container(9000).ListItem.Property(id),own) + !String.IsEmpty(Container(9000).ListItem.Property(widget))</visible>
					<control type="grouplist" id="18001">
						<include>WidgetGroupListCommon</include>
						<include content="WidgetListPoster">
							<param name="content_path" value="$INFO[Container(9000).ListItem.Property(widget)]"/>
							<param name="widget_header" value="$INFO[Container(9000).ListItem.Label]"/>
							<param name="widget_target" value="$INFO[Container(9000).ListItem.Property(target)]"/>
							<param name="list_id" value="18100"/>
							<param name="list_visible" value="true"/>
						</include>
					</control>
				</control>
				<control type="group" id="5000">""")
HIDE={'Movie':'movies','TVShow':'tvshows','Music':'music','MusicVideo':'musicvideos','TV':'livetv','Radio':'radio','Games':'games','Programs':'addons','Pictures':'pictures','Videos':'video','Fav':'favorites','Weather':'weather'}
hide=lambda t:re.sub(r'Skin\.SetBool\(HomeMenuNo(\w+)Button\)',lambda m:f'{RUN}hide,{HIDE[m[1]]})',t)
s=hide(s);wr('Includes.xml',hide(rd('Includes.xml')))
s=sub(s,'\t\t<include>DefaultBackground</include>\n','''\t\t<include>DefaultBackground</include>
		<control type="image">
			<depth>DepthBackground</depth>
			<include>FullScreenDimensions</include>
			<texture colordiffuse="99FFFFFF">colors/black.png</texture>
			<visible>Player.HasVideo</visible>
		</control>
''')
wr('Home.xml',s)
s=rd('DialogButtonMenu.xml');s=sub(s,'name="height" value="80"','name="height" value="120"');wr('DialogButtonMenu.xml',s)
s=rd('Includes_Buttons.xml')
s=s.replace('<texture colordiffuse="dialog_tint" border="26">lumen/dialog.png','<texture colordiffuse="dialog_tint">colors/white.png')
s=sub(s,'\t<include name="IconButton">','''	<include name="LumenPill">
		<param name="visible">true</param>
		<definition>
			<control type="button" id="$PARAM[control_id]">
				<top>4</top>
				<width min="200">auto</width>
				<height>72</height>
				<font>font27</font>
				<label>$PARAM[label]</label>
				<align>center</align>
				<aligny>center</aligny>
				<textoffsetx>44</textoffsetx>
				<onclick>$PARAM[onclick]</onclick>
				<texturefocus border="35" colordiffuse="focus_tint">lumen/pill-focus.png</texturefocus>
				<texturenofocus border="35">lumen/pill.png</texturenofocus>
				<visible>$PARAM[visible]</visible>
			</control>
		</definition>
	</include>
	<include name="IconButton">''')
wr('Includes_Buttons.xml',s)
for f in('MyVideoNav.xml','MyMusicNav.xml'):
    s=rd(f);s=re.sub(r'<views>([^<]*)</views>',lambda m:'<views>54,'+','.join(v for v in m[1].split(',') if v.strip()!='54')+'</views>',s);wr(f,s)
# ---------- Einstellungen ----------
s=rd('SkinSettings.xml')
s=re.sub(r'\t<onload condition="String.IsEmpty\(Skin.String\(background_overlay\)\)">.*?</onload>\n','',s)
a=s.index('\t\t\t\t<control type="button" id="607">');b=s.index('\t\t\t\t<control type="button" id="608">')
cyc=''.join(f'\t\t\t\t\t<onclick condition="String.IsEqual(Skin.String(lumen_background),{i})">Skin.SetString(lumen_background,{(i+1)%8})</onclick>\n' for i in range(7,0,-1))
s=s[:a]+'''				<control type="button" id="607">
					<label>$LOCALIZE[31700]</label>
					<label2>$VAR[BackgroundOverlayTypeVar]</label2>
					<include>DefaultSettingButton</include>
'''+cyc+'''					<onclick condition="String.IsEmpty(Skin.String(lumen_background)) | String.IsEqual(Skin.String(lumen_background),0)">Skin.SetString(lumen_background,1)</onclick>
				</control>
				<control type="button" id="6071">
					<label>$LOCALIZE[31701]</label>
					<label2>$INFO[Skin.String(lumen_image)]</label2>
					<include>DefaultSettingButton</include>
					<onclick>Skin.SetImage(lumen_image)</onclick>
				</control>
				<control type="button" id="6072">
					<label>- $LOCALIZE[31702]</label>
					<include>DefaultSettingButton</include>
					<onclick>Skin.Reset(lumen_image)</onclick>
					<enable>!String.IsEmpty(Skin.String(lumen_image))</enable>
				</control>
'''+s[b:]
btn=lambda i,l,on,l2='':f"""				<control type="button" id="{i}">
					<label>$LOCALIZE[{l}]</label>
					{l2 and '<label2>'+l2+'</label2>'}
					<include>DefaultSettingButton</include>
					<onclick>{on}</onclick>
				</control>
"""
s=re.sub(r'\t{4}<control type="radiobutton" id="\d+">(?:(?!</control>).)*HomeMenuNo(?:(?!</control>).)*</control>\n','',s,flags=re.S)
s=re.sub(r'\t*<enable>!Skin.HasSetting\(HomeMenuNo\w+\)</enable>\n','',s)
for i,l in((6110,342),(627,342),(6120,20343),(626,20343),(6130,2),(625,2)):
    k=s.index(f'id="{i}"');s=s[:k]+s[k:].replace('<label>- ',f'<label>$LOCALIZE[{l}]: ',1)
k=s.index('\t\t\t\t<control type="radiobutton" id="621">')
s=s[:k]+btn(6201,31720,RUN+'edit)')+"""				<control type="radiobutton" id="6202">
					<label>$LOCALIZE[31725]</label>
					<include>DefaultSettingButton</include>
					<selected>!Skin.HasSetting(lumen_no_editpill)</selected>
					<onclick>Skin.ToggleSetting(lumen_no_editpill)</onclick>
				</control>
"""+s[k:]
k=s.index('\t\t\t\t<control type="radiobutton" id="605">')
s=s[:k]+btn(6051,31723,RUN+'color)','[COLOR button_focus]$LOCALIZE[31727][/COLOR]')+btn(6052,31726,RUN+'ring)')+s[k:]
wr('SkinSettings.xml',s)
s=rd('Variables.xml')
a=s.index('\t<variable name="BackgroundOverlayTypeVar">');b=s.index('</variable>',a)
s=s[:a]+'\t<variable name="BackgroundOverlayTypeVar">\n'+''.join(f'\t\t<value condition="String.IsEqual(Skin.String(lumen_background),{i})">$LOCALIZE[{31710+i}]</value>\n' for i in range(1,8))+'\t\t<value>$LOCALIZE[31710]</value>\n\t'+s[b:]
wr('Variables.xml',s)
# ---------- Texte ----------
T={31700:('Lumen background','Lumen-Hintergrund','Lumen pozadina'),31701:('Own background image','Eigenes Hintergrundbild','Vlastita slika pozadine'),31702:('Remove own image','Eigenes Bild entfernen','Ukloni vlastitu sliku'),
31710:('Lumen',)*3,31711:('Midnight','Mitternacht','Ponoć'),31712:('Aurora','Polarlicht','Polarna svjetlost'),31713:('Dusk','Dämmerung','Sumrak'),31714:('Embers','Glut','Žar'),31715:('Forest','Wald','Šuma'),31716:('Graphite','Graphit','Grafit'),31717:('Black','Schwarz','Crna'),
31720:('Edit menu','Menü bearbeiten','Uredi izbornik'),31721:('Add tile','Kachel hinzufügen','Dodaj pločicu'),31722:('Restore default menu','Standardmenü wiederherstellen','Vrati zadani izbornik'),31723:('Accent colour','Akzentfarbe','Boja isticanja'),31724:('Edit','Bearbeiten','Uredi'),31725:('Show "Edit" on the home screen','„Bearbeiten“ auf der Startseite zeigen','Prikaži „Uredi“ na početnom zaslonu'),31726:('Focus frame: white / accent colour','Fokusrand: weiss / Akzentfarbe','Okvir fokusa: bijeli / boja isticanja'),31727:('Current','Aktuell','Trenutačno'),
31730:('Move left','Nach links','Pomakni lijevo'),31731:('Move right','Nach rechts','Pomakni desno'),31732:('Rename','Umbenennen','Preimenuj'),31733:('Remove from menu','Aus dem Menü entfernen','Ukloni iz izbornika'),31734:('From favourites','Aus Favoriten','Iz favorita'),31735:('Add-on','Addon','Dodatak'),31736:('Folder','Ordner','Mapa'),31737:('Android app','Android-App','Android aplikacija'),31739:('Nothing found.','Nichts gefunden.','Ništa nije pronađeno.'),31740:('The menu holds up to %d tiles.','Ins Menü passen höchstens %d Kacheln.','U izbornik stane najviše %d pločica.'),31741:('Move to start','Ganz nach vorne','Na početak'),31742:('Move to end','Ganz nach hinten','Na kraj'),31743:('At least one tile has to stay.','Eine Kachel muss bleiben.','Jedna pločica mora ostati.'),31744:('Remove this tile?','Diese Kachel entfernen?','Ukloniti ovu pločicu?'),31745:('Your own order, names and tiles will be lost.','Deine Reihenfolge, Namen und eigenen Kacheln gehen dabei verloren.','Tvoj redoslijed, nazivi i vlastite pločice bit će izgubljeni.')}
q=lambda t:t.replace('"','\\"')
for n,l in enumerate(('en_gb','de_de','hr_hr')):
    with open(f'{DST}/language/resource.language.{l}/strings.po','a',encoding='utf-8') as o:
        for k,v in T.items(): o.write(f'\nmsgctxt "#{k}"\nmsgid "{q(v[0])}"\nmsgstr "{"" if n==0 else q(v[n])}"\n')
# ---------- Farben ----------
base={'primary_background':'FF0D0E11','secondary_background':'FF15161A','dialog_tint':'FF1A1D22','background':'FF0D0E11','bg_image':'FF909090','bg_overlay':'40FFFFFF','black':'FF000000','white':'FFF5F5F3','soft':'FFB9BCC3','grey':'FF9A9DA5','blue':'FF9DBBDD','red':'FFE0705A','button_focus':'FFF2A93B','button_alt_focus':'80F2A93B','text_shadow':'33000000','border_alpha':'60FFFFFF','disabled':'40FFFFFF','selected':'FFF2A93B','focus_tint':'FFFFFFFF','invalid':'FFFF5A4A'}
def colors(f,d): open(f'{DST}/colors/{f}.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<colors>\n'+''.join(f'\t<color name="{k}">{v}</color>\n' for k,v in d.items())+'</colors>\n')
colors('defaults',base)
ACC=[('bernstein','F2A93B'),('gelb','F5D547'),('gold','D4AF37'),('orange','F58235'),('koralle','FF7A66'),('rot','E5484D'),
('kirsche','C2255C'),('pink','F06BB0'),('flieder','C9A7F5'),('violett','9B6DFF'),('indigo','6C7BFF'),('blau','3B8BFF'),
('eisblau','8FC3EA'),('cyan','35C9E8'),('tuerkis','2EC4B6'),('mint','8FE3C0'),('gruen','4CC26A'),('limette','B5DB4C'),
('salbei','9CC9A3'),('oliv','A3A35A'),('sand','D9C3A0'),('kupfer','C77B4F'),('silber','B8BEC9'),('weiss','F5F5F3')]
for f,v in ACC:
    d={**base,'button_focus':'FF'+v,'selected':'FF'+v,'button_alt_focus':'80'+v}
    if f!='bernstein': colors(f,d)
    colors(f+'-rand',{**d,'focus_tint':'FF'+v})
os.makedirs(DST+'/scripts',exist_ok=True)
t=open(HERE+'/scripts/lumen.py',encoding='utf-8').read()
open(DST+'/scripts/lumen.py','w',encoding='utf-8').write(sub(t,'    #COLORS#\n',''.join(f"    ('{f}', '{v}'),\n" for f,v in ACC)))
# ---------- Schrift: Roboto wie auf Android TV ----------
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
V='/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
for n,w in(('Light',300),('Regular',400),('Medium',500)): 
    t=instantiateVariableFont(TTFont(V),{'wght':w,'wdth':100})
    for cm in t['cmap'].tables:
        if cm.isUnicode() and 0xB7 in cm.cmap: cm.cmap[0x2219]=cm.cmap[0xB7]
    t.save(f'{DST}/fonts/Lumen-{n}.ttf')
s=rd('Font.xml')
i=s.index('<fontset id="Default"');j=s.index('</fontset>',i)+10
old=s[i:j];new=old
def f1(m):
    b=m[0];bold='bold' in b
    b=re.sub(r'NotoSans-Regular\.ttf','Lumen-Medium.ttf' if bold else 'Lumen-Regular.ttf',b)
    b=b.replace('Roboto-Thin.ttf','Lumen-Light.ttf').replace('<size>70','<size>58')
    return re.sub(r'\s*<style>(bold|lighten)</style>','',b)
new=re.sub(r'<font>.*?</font>',f1,old,flags=re.S)
ext=lambda reg,med:''.join(f'\t\t<font>\n\t\t\t<name>{n}</name>\n\t\t\t<filename>{med if m else reg}</filename>\n\t\t\t<size>{z}</size>\n\t\t</font>\n' for n,z,m in(('font_tile',30,0),('font_tile_focus',30,1),('font_brand',44,1)))
new=new.replace('\t</fontset>',ext('Lumen-Regular.ttf','Lumen-Medium.ttf')+'\t</fontset>')
noto=old.replace('id="Default" idloc="15109"','id="Noto Sans (alle Schriftzeichen)"').replace('\t</fontset>',ext('NotoSans-Regular.ttf','NotoSans-Regular.ttf')+'\t</fontset>')
rest=s[j:].replace('\t</fontset>',ext('arial.ttf','arial.ttf')+'\t</fontset>')
wr('Font.xml',s[:i]+new+'\n\t'+noto+rest)
# ---------- addon.xml ----------
s=open(DST+'/addon.xml',encoding='utf-8').read()
res=s[s.index('\t<extension point="xbmc.gui.skin"'):s.index('\t<extension point="xbmc.addon.metadata"')]
open(DST+'/addon.xml','w',encoding='utf-8').write('''<?xml version="1.0" encoding="UTF-8"?>
<addon id="skin.lumen" version="1.1.0" name="Lumen" provider-name="Brgic, phil65, Ichabod Fletchman">
	<requires>
		<import addon="xbmc.gui" version="5.17.0"/>
	</requires>
'''+res+'''	<extension point="xbmc.addon.metadata">
		<platform>all</platform>
		<license>CC BY-SA 4.0, GNU GENERAL PUBLIC LICENSE Version 2.0</license>
		<source>https://github.com/Brgic/Lumen_Kodi</source>
		<assets>
			<icon>resources/icon.png</icon>
			<fanart>resources/fanart.jpg</fanart>
		</assets>
		<summary lang="en_GB">Lumen – calm, dark skin with one row of tiles</summary>
		<summary lang="de_DE">Lumen – ruhiger, dunkler Skin mit einer Kachelleiste</summary>
		<summary lang="hr_HR">Lumen – mirna, tamna presvlaka s jednim redom pločica</summary>
		<description lang="en_GB">Kodi in the look of Lumen TV: dark tiles, white focus ring, warm light. Based on Estuary by phil65 and Ichabod Fletchman (Team Kodi).</description>
		<description lang="de_DE">Kodi im Look von Lumen TV: dunkle Kacheln, weisser Fokusrand, warmes Licht. Basiert auf Estuary von phil65 und Ichabod Fletchman (Team Kodi).</description>
		<description lang="hr_HR">Kodi u izgledu Lumen TV-a: tamne pločice, bijeli okvir fokusa, toplo svjetlo. Temelji se na Estuaryju autora phil65 i Ichabod Fletchman (Team Kodi).</description>
	</extension>
</addon>
''')
os.makedirs(DST+'/resources',exist_ok=True)
from PIL import Image
m=Image.open(MARK).convert('RGBA');ic=Image.new('RGB',(512,512),(0x16,0x19,0x1d));k=m.resize((288,288),1);ic.paste(k,(112,112),k);ic.save(DST+'/resources/icon.png')
shutil.copy(DST+'/extras/backgrounds/lumen0.jpg',DST+'/resources/fanart.jpg')
o=open(DST+'/LICENSE.txt',encoding='utf-8').read()
open(DST+'/LICENSE.txt','w',encoding='utf-8').write('Lumen is a modified version of Estuary. Changes: home screen, colours, textures, fonts, backgrounds, settings.\nThe same licences apply. Original notice:\n\n'+o)
for p in glob.glob(DST+'/xml/*.xml')+glob.glob(DST+'/colors/*.xml')+[DST+'/addon.xml']: subprocess.check_call(['xmllint','--noout',p])
print('ok')
