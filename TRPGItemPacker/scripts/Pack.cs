using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using Elements.Core;
using D = Elements.Core.DataTreeDictionary;
using L = Elements.Core.DataTreeList;
using V = Elements.Core.DataTreeValue;
using N = Elements.Core.DataTreeNode;

// Operate on the typed Resonite tree. Preserve native delegates and unowned data.
public sealed class PackerRecord {
    readonly D tree, item, system, ui, layoutIcon;
    readonly List<N> types;
    int serial = 0x1000000;
    static D Load(string path) {
        using var stream = File.OpenRead(path);
        return DataTreeConverter.LoadAuto(stream);
    }
    static string Text(N n) => (string)((V)n).Value;
    static D Field(D d,string name) => (D)d[name];
    static string Name(D d) => Text(Field(d,"Name")["Data"]);
    static IEnumerable<D> Slots(D slot) => ((L)slot["Children"]).Children.Cast<D>();
    static IEnumerable<D> Components(D slot) => ((L)Field(slot,"Components")["Data"]).Children.Cast<D>();
    static D Child(D root,string name) => Slots(root).Single(n => Name(n)==name);
    static string TypeOf(D c,List<N> names) => Text(names[Convert.ToInt32(((V)c["Type"]).Value)]);
    static void Set(D d,string key,IConvertible value) => d.Children[key]=new V(value);
    string NewId() => (serial++).ToString("x8")+"-0000-0000-0000-000000000000";
    public PackerRecord(string file,string expected) {
        tree=Load(file);
        types=((L)tree["Types"]).Children;
        item=Child(Field(tree,"Object"),expected);
        MoveEditorSections();
        system=Child(item,"System");
        ui=Child(item,"UI");
        // Neither the empty cloud-variable placeholder nor the retired test
        // receiver participates in the native Flux or the live surface.
        DropChild(item,"CV");
        DropChild(Child(Child(item,"GRSSystem"),"Visual"),"TargetQuad");
        var icons=Child(Child(item,"Assets"),"Sidebar icons");
        Set(Field(Child(icons,"footsteps"),"Name"),"Data","pin");
        ReplaceLegacySettings();
        layoutIcon=Child(Child(Child(ui,"操作パネル"),"uix-button--pe-camera"),"Icon");
        var obsolete=Child(item,"TRPGItemPacker by hamadori V0.1 - Child");
        if(Slots(obsolete).Any() || Components(obsolete).Any())
            throw new InvalidDataException("Unexpected content in legacy child");
        ((L)item["Children"]).Children.Remove(obsolete);
        UseReceiverInput();
        AlignPanel();
        GuardPanelExpansion();
        BindEditorOutputs();
        RemovePublicHeader();
        SimplifyAudience();
        BindPanelVisibility();
        SimplifyPanel();
        SimplifyPanelColors();
        AddFollowTemplate();
        ConfigureSidebarButtons();
        DropChild(system,"UI settings");
        AddReceivable();
        BindColorOutputs();
    }
    static List<N> Entries(D data,string key) => ((L)Field(data,key)["Data"]).Children;
    static void DropChild(D parent,string name) => ((L)parent["Children"]).Children.Remove(Child(parent,name));
    static string Id(D data,string key) => Text(Field(data,key)["ID"]);
    void MoveEditorSections() {
        // Only the fixed V2.1 input has a separate editor ObjectRoot.
        var legacy=Child(item,"Astra");
        var system=Child(legacy,"System");
        var sections=((L)item["Children"]).Children;
        sections.InsertRange(sections.IndexOf(legacy),new[]{Child(legacy,"UI"),Child(legacy,"State"),system});
        sections.Remove(legacy);
        var assets=Child(item,"Assets");
        ((L)assets["Children"]).Children.AddRange(Slots(Child(legacy,"Assets")));
        Entries(item,"Components").Add(Components(legacy).Single(c=>TypeOf(c,types).EndsWith(".AI_GeneratedContent")));

        // Button targets and Root ports must never broadcast into Panel/Nodes.
        var oldId=Text(legacy["ID"]);
        foreach(var field in Dicts(legacy))
            if(field.ContainsKey("Data") && field["Data"] is V v && v.Value is string id && id==oldId)
                Set(field,"Data",Text(system["ID"]));
    }
    void RemovePublicHeader() {
        var panel=Child(ui,"公開範囲");
        var sidebar=Child(system,"Driver.Sidebar");
        foreach(var (name,theme) in new[]{("pe-public-title","Text contrast"),
                                         ("uix-button--pe-public-close","Normal button theme")}) {
            var ids=Definitions(Child(panel,name)).ToHashSet();
            var drives=Entries(Component(Child(sidebar,theme),".ValueMultiDriver<colorX>"),"Drives");
            if(drives.RemoveAll(d=>ids.Contains(Text(((D)d)["Data"])))!=1)
                throw new InvalidDataException("Unexpected public header drive: "+name);
            DropChild(panel,name);
        }
    }
    void SimplifyAudience() {
        var state=Child(item,"State");
        DropChild(state,"Editor diagnostics");
        var sidebar=Child(system,"Driver.Sidebar");
        var settings=Child(system,"UI settings");
        var audience=Child(state,"Public audience display");
        // Retain the row's Active field and its existing shield and text references.
        var row=Child(Child(ui,"公開範囲"),"uix-button--pe-public-pl");
        Set(Field(row,"Name"),"Data","pe-public-fixed");
        var label=Child(row,"pe-public-pl-label");
        Set(Field(label,"Name"),"Data","pe-public-fixed-label");
        DropChild(row,"Border");
        DropChild(row,"Hover");
        Entries(row,"Components").RemoveAll(c=>TypeOf((D)c,types).EndsWith(".UIX.Button") ||
            TypeOf((D)c,types).EndsWith(".ButtonDynamicImpulseTrigger"));
        // Reuse the active theme drive and foreground without a clickable button.
        var background=Component(row,".UIX.Image");
        Set(Field(background,"InteractionTarget"),"Data",false);
        var visual=Child(sidebar,"public-pl visual");
        var ink=Component(Child(visual,"Ink"),".BooleanValueDriver<colorX>");
        Field(Component(label,".UIX.Text"),"Color").Children["Data"]=Field(ink,"TrueValue")["Data"];
        Field(Component(Child(row,"Icon"),".UIX.Image"),"Tint").Children["Data"]=Field(ink,"TrueValue")["Data"];
        List<N> Colors(D slot) => Entries(Component(slot,".ValueMultiDriver<colorX>"),"Drives");
        var face=Component(Child(visual,"Face"),".BooleanValueDriver<colorX>");
        Colors(Child(sidebar,"Normal button theme")).RemoveAll(n=>Text(((D)n)["Data"])==Id(face,"FalseValue"));
        var active=Colors(Child(sidebar,"Active button theme")).Cast<D>().Single(n=>Text(n["Data"])==Id(face,"TrueValue"));
        Set(active,"Data",Id(background,"Tint"));
        Field(background,"Tint").Children["Data"]=Field(face,"TrueValue")["Data"];
        DropChild(sidebar,"public-pl visual");
        DropChild(sidebar,"public-pl");

        var display=Component(audience,".ValueMultiDriver<bool>");
        TakePart(audience,".ValueCopy<bool>");
        MergeVisual(display,"public-gm");
        var port=Child(Child(system,"PackerUIStyle"),"Output:PublicGM");
        Set(Field(Field(Components(port).ElementAt(1),"Data"),"Drive"),"Data",Id(display,"Value"));
        DropChild(settings,"GM restriction");
        DropChild(sidebar,"public-gm");
        for(int i=1;i<=8;i++) DropChild(audience,"PL "+i);
    }
    D TakePart(D slot,string suffix) {
        var part=Components(slot).Single(c=>TypeOf(c,types).EndsWith(suffix));
        Entries(slot,"Components").Remove(part);
        return Field(part,"Data");
    }
    void MergeVisual(D display,string key) {
        var visual=Child(Child(system,"Driver.Sidebar"),key+" visual");
        TakePart(visual,".ValueCopy<bool>");
        Entries(display,"Drives").AddRange(Entries(TakePart(visual,".ValueMultiDriver<bool>"),"Drives"));
    }
    void BindPanelVisibility() {
        var settings=Child(system,"UI settings");
        var sidebar=Child(system,"Driver.Sidebar");
        var toolbar=Child(ui,"操作パネル");
        void Bind(string key,string name) {
            var slot=Child(settings,name);
            // The opener remains available when the submenu it controls is hidden.
            var opener=Child(toolbar,"uix-button--pe-"+(key=="edit"?"edit-open":key));
            // The editing state already drives the button and receiver separately.
            var owner=key=="edit"?Child(opener,"Submenu arrow"):opener;
            var display=AddPart(owner,"ValueMultiDriver<bool>",("Drives",null));
            Field(display,"Drives").Children["Data"]=new L();
            // Keep the Value ID already targeted by the PackerUI output proxy.
            display.Children["Value"]=Field(TakePart(slot,".ValueField<bool>"),"Value");
            void Include(D source) {
                var copy=TakePart(source,".ValueCopy<bool>");
                if(Text(Field(copy,"Source")["Data"])!=Id(display,"Value"))
                    throw new InvalidDataException("Unexpected visibility source: "+Name(source));
                Entries(display,"Drives").Add(Field(copy,"Target"));
            }
            Include(slot);
            if(Components(slot).Any() || Slots(slot).Any()) throw new InvalidDataException(name);
            DropChild(settings,name);
            Include(Child(toolbar,"Link to "+key));
            // The editor drives the edit highlight and receiver from the same state.
            if(key!="edit") MergeVisual(display,key);
        }
        Bind("color","Original color panel");
        Bind("public","Public panel visibility");
        Bind("edit","Edit panel visibility");
        foreach(var key in new[]{"follow","public-all"}) {
            var visual=Child(sidebar,key+" visual");
            TakePart(visual,".ValueCopy<bool>");
            var display=Component(visual,".ValueMultiDriver<bool>");
            display.Children["Value"]=Field(Component(Child(sidebar,key),".ValueField<bool>"),"Value");
            DropChild(sidebar,key);
        }
    }
    void ReplaceLegacySettings() {
        var legacy=Child(Child(item,"SettingUI"),"ActiveControlSlot");
        // Preserve the saved field ID shared by the receiver gate and the Snap button.
        var toggle=Child(Child(Child(legacy,"MainSettingUI"),"Layout"),"ToggleSnap");
        var snap=Child(Child(ui,"操作パネル"),"uix-button--pe-snap");
        AddPart(snap,"ValueField<bool>").Children["Value"]=Field(Component(toggle,".UIX.Checkbox"),"State");

        var color=Child(legacy,"ColorSubMenu");
        DropChild(item,"SettingUI");

        // Retain the color editor, native button delegates and Canvas collider.
        // The backdrop and help live in its RectTransform space, behind the controls.
        var rear=Child(ui,"Color panel rear cover");
        var front=Child(rear,"Color panel background");
        var help=Child(rear,"Color setting help");
        DropChild(rear,"Color panel background");
        DropChild(rear,"Color setting help");
        DropChild(ui,"Color panel rear cover");
        TakePart(rear,".UIX.Canvas");
        TakePart(rear,".BoxCollider");
        TakePart(rear,".ValueCopy<bool>");
        Set(Field(rear,"Name"),"Data","Rear cover");
        Set(Field(rear,"Active"),"Data",true);
        SetPosition(rear);
        for(int i=0;i<3;i++) Entries(rear,"Scale")[i]=new V(1.0);
        Set(Field(front,"Name"),"Data","Backdrop");
        var tint=TakePart(front,".ValueCopy<colorX>");
        AddPart(front,"DynamicValueVariableDriver<colorX>",("VariableName","PanelColor.Main"),
            ("Target",Text(Field(tint,"Target")["Data"])));
        Set(Field(front,"OrderOffset"),"Data",-1L);
        Set(Field(Component(front,".UIX.Image"),"Material"),"Data",
            Text(Component(Child(Child(item,"Assets"),"Toolbar front"),".UI_UnlitMaterial")["ID"]));
        DropChild(Child(item,"Assets"),"Color panel background material");
        ((L)front["Children"]).Children.Add(rear);
        ((L)color["Children"]).Children.Insert(0,front);
        ((L)color["Children"]).Children.Add(help);
        ((L)ui["Children"]).Children.Add(color);

        // Keep the visible picker and both buttons referenced by the cloud
        // variable graph. Their placement comes from the common layout plan.
        var layout=Child(color,"Layout");
        var picker=Child(layout,"PanelCalor");
        var halves=Child(Child(picker,"Horizontal Layout"),"Panel");
        var image=Child(Child(halves,"Right"),"Image");
        var button=Child(image,"Button");
        var rows=Slots(Child(layout,"Panel"));
        var label=Child(Child(rows.Single(n=>Slots(n).Any(x=>Name(x)=="Title")),"Title"),"Text");
        var actions=rows.Single(n=>Slots(n).Any(x=>Name(x)=="CVRead"));
        var read=Child(actions,"CVRead");
        var write=Child(actions,"CVWrite");
        Set(Field(button,"Name"),"Data","ColorPicker");
        ((L)button["Children"]).Children.Add(label);
        foreach(var action in new[]{read,write}) {
            TakePart(action,".UIX.LayoutElement");
            // The old Main color drivers on the cloud buttons have no target.
            var unusedDriver=TakePart(action,".DynamicValueVariableDriver<colorX>");
            if(Text(Field(unusedDriver,"Target")["Data"])!=null)
                throw new InvalidDataException("Unexpected color target on "+Name(action));
        }
        ((L)color["Children"]).Children.AddRange(new[]{button,read,write});

        // A single ButtonEditColorX can bind the same field in both formats.
        // Discard the hidden half, obsolete channel editors and old callback.
        var target=Field(Component(picker,".ColorXMemberEditor"),"_target");
        var click=Component(button,".UIX.Button");
        Field(click,"Pressed").Children["Data"]=Field(Component(read,".UIX.Button"),"Pressed")["Data"];
        Entries(click,"ColorDrivers").Clear();
        AddPart(button,"ButtonEditColorX",("Target",Text(target["Data"])),("Continuous",true),("Alpha",true),("HDR",true));
        var themes=Child(Child(system,"Driver.Sidebar"),"normal for native color panel");
        var unused=Id(Component(image,".UIX.Image"),"Tint");
        Entries(Component(themes,".ValueMultiDriver<colorX>"),"Drives").RemoveAll(n=>Text(((D)n)["Data"])==unused);
        DropChild(color,"Layout");
        Entries(color,"Components").RemoveAll(c=>TypeOf((D)c,types).EndsWith(".DynamicValueVariableDriver<colorX>"));
        TakePart(color,".ValueMultiDriver<colorX>");
        TakePart(color,".UIX.Image");
        TakePart(color,".UIX.OverlappingLayout");
    }
    void SimplifyPanel() {
        var panel=Child(item,"Panel");
        var open=Child(panel,"OpenPanel");
        var slider=Child(open,"ScaleSlider");
        var state=Child(Child(item,"DV"),"State");
        // The slider is the writable PanelSize field. Read its position for the
        // mesh and border too, without a second provider bound to the same key.
        var size=Components(state).Single(c=>TypeOf(c,types).EndsWith(".DynamicValueVariable<float3>")
            && Text(Field(Field(c,"Data"),"VariableName")["Data"])=="PanelSize");
        var oldId=Id(Field(size,"Data"),"Value");
        var quad=Child(Child(open,"Surface"),"Quad");
        foreach(var c in Components(quad).Concat(Components(Child(open,"Border")))
            .Where(c=>TypeOf(c,types).EndsWith(".Float3ToFloat2SwizzleDriver"))) {
            var source=Field(Field(c,"Data"),"Source");
            if(Text(source["Data"])==oldId) Set(source,"Data",Id(slider,"Position"));
        }
        Entries(state,"Components").Remove(size);
        // The legacy scale switch is disabled and its second driver pins the
        // panel to the unit scale already stored on the slot.
        var toggle=Component(panel,".DynamicValueVariableDriver<bool>");
        var scale=Component(panel,".BooleanValueDriver<float3>");
        if((bool)((V)Field(toggle,"Enabled")["Data"]).Value ||
            Text(Field(toggle,"Target")["Data"])!=Id(scale,"State") ||
            Text(Field(scale,"TargetField")["Data"])!=Id(panel,"Scale"))
            throw new InvalidDataException("Unexpected panel scale wiring");
        Entries(panel,"Components").RemoveAll(n=>Field((D)n,"Data")==toggle || Field((D)n,"Data")==scale);
        // The template has orphaned drivers on the panel. Keep
        // components with a target even when the control starts out disabled.
        void PruneDrivers(D slot) {
            Entries(slot,"Components").RemoveAll(n=>{
                var c=(D)n;
                var type=TypeOf(c,types);
                var data=Field(c,"Data");
                if(type.EndsWith(".ValueMultiDriver<colorX>"))
                    Entries(data,"Drives").RemoveAll(x=>Text(((D)x)["Data"])==null);
                return (type.Contains(".DynamicValueVariableDriver<") || type.EndsWith(".ValueCopy<float3>")
                    || type.EndsWith(".Float3ToFloat2SwizzleDriver")) && Text(Field(data,"Target")["Data"])==null;
            });
            foreach(var child in Slots(slot)) PruneDrivers(child);
        }
        PruneDrivers(panel);
    }
    void SimplifyPanelColors() {
        // Keep the template's additive title and outline. Only the warning
        // needs the UI's contrasting TextMain with alpha blending.
        var assets=Child(item,"Assets");
        var text=Child(assets,"TextColor");
        var title=Leaf(assets,text,"TitleColor",true);
        var material=Component(title,".TextUnlitMaterial");
        foreach(var mode in new[]{"OpenPanel","ClosePanel"}) {
            var slot=Child(Child(Child(item,"Panel"),mode),"Title");
            var renderer=Component(slot,".TextRenderer");
            Set((D)Entries(renderer,"Materials").Single(),"Data",Text(material["ID"]));
        }
        Set(Field(Component(text,".TextUnlitMaterial"),"BlendMode"),"Data","Alpha");

        // Keep each single-use color calculation and drive its material
        // directly. BG has no remaining consumer since Main supplies it.
        var colors=Child(Child(item,"DV"),"UIColorList");
        var graph=Slots(colors).Single(s=>Name(s).Contains(">Drive.UIColors<"));
        var nodes=((L)graph["Children"]).Children;
        var before=nodes.Count;
        void RemoveColorVariable(string name,D consumer=null) {
            var variable=Components(colors).Single(c=>TypeOf(c,types).EndsWith(".DynamicValueVariable<colorX>") &&
                Text(Field(Field(c,"Data"),"VariableName")["Data"])==name);
            var field=Id(Field(variable,"Data"),"Value");
            var drive=Slots(graph).Single(s=>Components(s).Any(c=>
                TypeOf(c,types).EndsWith(".FieldDriveBase<colorX>+Proxy") && Text(Field(Field(c,"Data"),"Drive")["Data"])==field));
            if(consumer==null) {
                nodes.Remove(drive);
            } else {
                var driver=Components(consumer).Single(c=>TypeOf(c,types).EndsWith(".DynamicValueVariableDriver<colorX>") &&
                    Text(Field(Field(c,"Data"),"VariableName")["Data"])==name);
                var target=Text(Field(Field(driver,"Data"),"Target")["Data"]);
                Set(Field(Component(drive,".FieldDriveBase<colorX>+Proxy"),"Drive"),"Data",target);
                Entries(consumer,"Components").Remove(driver);
            }
            Entries(colors,"Components").Remove(variable);
        }
        RemoveColorVariable("PanelColor.BG");
        RemoveColorVariable("PanelColor.TextMain",title);
        RemoveColorVariable("PanelColor.OnlyChroma",Child(assets,"QuadCrossMaterial"));
        Set(Field(graph,"Name"),"Data",Name(graph).Replace($"({before} Nodes)",$"({nodes.Count} Nodes)"));
    }
    D AddPart(D slot,string type,params (string name,IConvertible value)[] fields) {
        var component=new D();
        Set(component,"Type",TypeIndex("[FrooxEngine]FrooxEngine."+type,tree));
        var data=new D();
        component.Children["Data"]=data;
        Set(data,"ID",NewId());
        Set(data,"persistent-ID",NewId());
        foreach(var pair in fields) {
            var field=new D();
            Set(field,"ID",NewId());
            Set(field,"Data",pair.value);
            data.Children[pair.name]=field;
        }
        ((L)Field(slot,"Components")["Data"]).Children.Add(component);
        return data;
    }
    void AddFollowTemplate() {
        var grab=Component(item,".Grabbable");
        Set(Field(grab,"ReparentOnRelease"),"Data",true);
        AddPart(system,"ReferenceField<[FrooxEngine]FrooxEngine.Grabbable>",("Reference",Text(grab["ID"])));
        var prototype=Child(Child(Child(item,"Assets"),"Sidebar icons"),"pipette");
        // Only the container is inactive. A copy under WorldParent starts active.
        var templates=Leaf(system,prototype,"Templates",false);
        Set(Field(templates,"Active"),"Data",false);
        var proxy=Leaf(templates,prototype,"Follow template",false);
        Set(Field(proxy,"Active"),"Data",true);
        AddPart(system,"DestroyProxy",("DestroyTarget",null));
        AddPart(proxy,"DestroyWithoutChildren");
        AddPart(proxy,"DynamicVariableSpace",("SpaceName","PackerFollow"),("OnlyDirectBinding",true));
        var vp=AddPart(proxy,"VirtualParent",("OverrideParent",null),
            ("_targetPos",Text(Field(proxy,"Position")["ID"])),
            ("_targetRot",Text(Field(proxy,"Rotation")["ID"])),
            ("_targetScl",Text(Field(proxy,"Scale")["ID"])));
        var dv=Leaf(proxy,prototype,"DV",false);
        // Remove the driver even if another object keeps the proxy alive.
        AddPart(dv,"DestroyProxy",("DestroyTarget",Text(vp["ID"])));
        AddPart(Leaf(dv,prototype,"State.Anchor",false),"DynamicReference<[FrooxEngine]FrooxEngine.Slot>",
            ("VariableName","PackerFollow/State.Anchor"),("TargetReference",Text(Field(vp,"OverrideParent")["ID"])));
        AddPart(Leaf(dv,prototype,"Static.Owner",false),"DynamicReferenceVariable<[FrooxEngine]FrooxEngine.Slot>",
            ("VariableName","PackerFollow/Static.Owner"),("Reference",Text(system["ID"])));
        AddPart(Leaf(dv,prototype,"Static.Cleanup",false),"DynamicReferenceVariable<[FrooxEngine]FrooxEngine.Slot>",
            ("VariableName","PackerFollow/Static.Cleanup"),("Reference",Text(dv["ID"])));
    }
    void UseReceiverInput() {
        var old=Child(ui,"Selection input");
        var quad=Child(Child(Child(Child(item,"Panel"),"OpenPanel"),"Surface"),"Quad");
        Component(quad,".GrabbableReceiverSurface");
        Component(quad,".MeshCollider");
        // Preserve both the pointer input and the global button event reference.
        var touch=Components(old).Single(c=>TypeOf(c,types).EndsWith(".TouchButton"));
        var enabled=Field(Field(touch,"Data"),"Enabled");
        Set(enabled,"Data",false);
        ((L)Field(quad,"Components")["Data"]).Children.Add(touch);
        ((L)ui["Children"]).Children.Remove(old);
    }
    static void SetPosition(D slot,double x=0,double y=0,double z=0) {
        var position=Entries(slot,"Position");
        position[0]=new V(x);
        position[1]=new V(y);
        position[2]=new V(z);
    }
    void AlignPanel() {
        var panel=Child(item,"Panel");
        var open=Child(panel,"OpenPanel");
        // The receiver quad and the border both read PanelCenterPosition.
        // Their parent transforms and the corner button share the item origin.
        SetPosition(panel);
        SetPosition(Child(open,"Surface"));
        SetPosition(Child(open,"CollapseToggle"));
        SetPosition(ui);
        foreach(var field in new[]{"Rotation","Scale"})
            Field(ui,field).Children["Data"]=Field(panel,field)["Data"];

        // Discard positions saved during a selection or grab in the base record.
        SetPosition(Child(ui,"Selection rectangle"));
        SetPosition(Child(ui,"Selection radial menu"));
        var guides=Child(Child(item,"GRSSystem"),"Visual");
        SetPosition(Child(guides,"GrabbingObjectGuideSphere"));
        SetPosition(Child(guides,"GuideShpereOnQuad"));

        // Keep one warning below the handle for both missing GM and missing PlayerConfig.
        var alert=Child(Child(item,"NoGMAlert - Parent"),"NoGMAlert");
        DropChild(item,"NoGMAlert - Parent");
        ((L)ui["Children"]).Children.Add(alert);
        SetPosition(alert,y:-0.0765);
        Set(Field(Component(alert,".TextRenderer"),"Text"),"Data",
            "TRPGItemPackerはGM限定ですが、GMがいません\nPlayerConfigでGMを設定してください");
    }
    void GuardPanelExpansion() {
        // Both placement and selection release can request a resize. Empty bounds
        // have Max.X = float.MinValue, which must never reach ScaleSlider.Position.
        var grip=Slots(Child(item,"Flux")).Single(s=>Name(s).Contains(">GripSnap<"));
        var bounds=Component(Child(grip,"BoundingBoxProperties"),".BoundingBoxProperties");
        var resize=Child(grip,"If");
        var write=Field(Component(resize,".If"),"OnTrue");
        var guard=Leaf(grip,resize,"Skip empty bounds",true);
        SetPosition(guard,1.98,1.14,-0.002);
        var branch=Component(guard,".If");
        Set(Field(branch,"Condition"),"Data",Id(bounds,"Empty"));
        Set(Field(branch,"OnTrue"),"Data",null);
        Set(Field(branch,"OnFalse"),"Data",Text(write["Data"]));
        Set(write,"Data",Text(branch["ID"]));
        // Any_Bool3 decides whether to write. Reuse its per-axis comparison
        // so a height increase cannot overwrite a wider panel, or vice versa.
        var less=Component(Child(grip,"LessThan_Float3"),".LessThan_Float3");
        var expand=Leaf(grip,Child(grip,"Mask_Float3"),"Expand only",true);
        SetPosition(expand,2.31,0.90,-0.002);
        var mask=Component(expand,".Mask_Float3");
        Set(Field(mask,"Mask"),"Data",Text(less["ID"]));
        Set(Field(mask,"OnTrue"),"Data",Text(Field(less,"B")["Data"]));
        Set(Field(mask,"OnFalse"),"Data",Text(Field(less,"A")["Data"]));
        var writer=Component(Child(grip,"WriteDynamicValueVariable`1"),".WriteDynamicValueVariable<float3>");
        // The root input is shared with the bounds calculation. Keep the reader.
        Set(Field(writer,"Target"),"Data",null);
        Set(Field(writer,"Value"),"Data",Text(mask["ID"]));
        Set(Field(grip,"Name"),"Data",Name(grip).Replace("(36 Nodes)","(38 Nodes)"));
    }
    void BindEditorOutputs() {
        var editor=Child(system,"PackerEditor");
        var drivers=Child(system,"Driver.UI");
        var frame=Child(ui,"Selection rectangle");
        void Bind(string port,D target,string key) {
            var proxy=Field(Components(Child(editor,"Output:"+port)).ElementAt(1),"Data");
            Set(Field(proxy,"Drive"),"Data",Id(target,key));
        }
        Bind("Visible",Child(ui,"操作パネル"),"Active");
        Bind("FrameVisible",frame,"Active");
        Bind("FramePosition",frame,"Position");
        Bind("FrameScale",frame,"Scale");
        Bind("MenuVisible",Child(ui,"Selection radial menu"),"Active");
        // The edit state feeds both PackerUI and the receiver, even when the toolbar is hidden.
        var edit=Child(Child(system,"Driver.Sidebar"),"edit-open visual");
        var display=Component(edit,".ValueMultiDriver<bool>");
        TakePart(edit,".ValueCopy<bool>");
        display.Children["Value"]=Field(Component(Child(drivers,"Active"),".ValueField<bool>"),"Value");
        var quad=Child(Child(Child(Child(item,"Panel"),"OpenPanel"),"Surface"),"Quad");
        var target=Field(Component(Child(drivers,"Active"),".ValueCopy<bool>"),"Target");
        Set(target,"Data",Id(Component(quad,".TouchButton"),"Enabled"));
        Entries(display,"Drives").Add(target);
        Bind("Active",display,"Value");
        DropChild(system,"Driver.UI");
    }
    void BindColorOutputs() {
        var sidebar=Child(system,"Driver.Sidebar");
        var state=Child(item,"State");
        List<N> Targets(string name)=>Entries(Component(Child(sidebar,name),".ValueMultiDriver<colorX>"),"Drives");
        void Include(string name,D slot) {
            var copy=TakePart(slot,".ValueCopy<colorX>");
            if(Text(Field(copy,"Source")["Data"])!=Id(Component(Child(sidebar,name),".ValueMultiDriver<colorX>"),"Value"))
                throw new InvalidDataException("Unexpected source for "+Name(slot));
            Targets(name).Add(Field(copy,"Target"));
        }
        // Dividers use the same foreground, with opacity applied by a shared material.
        var assets=Child(item,"Assets");
        var material=Component(Leaf(assets,Child(assets,"Button faces"),"Dividers",true),".UI_UnlitMaterial");
        Entries(material,"Tint")[3]=new V(0.22f);
        var lines=Targets("Dividers");
        foreach(var line in Slots(Child(ui,"操作パネル")).Where(s=>Name(s).StartsWith("Divider "))) {
            var image=Component(line,".UIX.Image");
            Set(Field(image,"Material"),"Data",Text(material["ID"]));
        }
        Targets("Text contrast").AddRange(lines);
        DropChild(sidebar,"Dividers");
        Targets("Normal button theme").AddRange(Targets("normal for native color panel"));
        DropChild(sidebar,"normal for native color panel");
        Include("Normal button theme",Child(state,"Public audience display"));
        Include("Text contrast",Child(Child(ui,"ColorSubMenu"),"Color setting help"));
        var title=Child(sidebar,"title for native color panel");
        var color=Entries(Component(title,".ValueMultiDriver<colorX>"),"Drives").Cast<D>().Single();
        AddPart(title,"DynamicValueVariableDriver<colorX>",("VariableName","TRPGItemPacker/Config.UI.DarkInk"),("Target",Text(color["Data"])));
        TakePart(title,".ValueMultiDriver<colorX>");
        TakePart(title,".ValueCopy<colorX>");
    }
    void PublishEditorSettings() {
        var dv=Child(item,"DV");
        var prototype=Child(Child(Child(item,"Assets"),"Sidebar icons"),"pipette");
        // Preserve field IDs for checkboxes and visibility conditions. Flux
        // reads the qualified variables, so no input port targets these IDs.
        void Publish(string name,string type,D source) {
            var dest=Leaf(dv,prototype,name,false);
            var variable=AddPart(dest,"DynamicValueVariable<"+type+">",("VariableName","TRPGItemPacker/"+name));
            variable.Children["Value"]=Field(source,"Value");
        }
        // Native Undo is unconditional. Discard the template's former switch.
        TakePart(system,".ValueField<bool>");
        var placement=Child(system,"Placement");
        Publish("State.ResetPlacement","bool",TakePart(placement,".ValueField<bool>"));
        var sidebar=Child(system,"Driver.Sidebar");
        foreach(var (slotName,key) in new[]{("Dark text","DarkInk"),("Light text","LightInk")}) {
            var source=Child(sidebar,slotName);
            Publish("Config.UI."+key,"colorX",TakePart(source,".ValueField<colorX>"));
            if(Components(source).Any() || Slots(source).Any()) throw new InvalidDataException(slotName);
            DropChild(sidebar,slotName);
        }
        var state=Child(item,"State");
        // Only list contents change. Publish each collection itself, keeping
        // a single backing SyncList for all readers and editing operations.
        void PublishList(D slot,string name) {
            var references=Components(slot).Any(c=>TypeOf(c,types).EndsWith(".ReferenceList<[FrooxEngine]FrooxEngine.Slot>"));
            var listType=references ? "[FrooxEngine]FrooxEngine.SyncRefList<[FrooxEngine]FrooxEngine.Slot>" : "[FrooxEngine]FrooxEngine.SyncFieldList<float3>";
            TakePart(slot,".ReferenceField<"+listType+">");
            var collection=Components(slot).Single();
            var dest=Leaf(dv,prototype,name,false);
            Entries(dest,"Components").Add(collection);
            AddPart(dest,"DynamicReferenceVariable<"+listType+">",("VariableName","TRPGItemPacker/"+name),
                ("Reference",Id(Field(collection,"Data"),references ? "References" : "Values")));
        }
        var selected=Child(state,"Selection");
        PublishList(selected,"State.Selection");
        PublishList(Child(selected,"Bounds min offsets"),"State.Selection.MinOffsets");
        PublishList(Child(selected,"Bounds max offsets"),"State.Selection.MaxOffsets");
        var move=Child(state,"MoveSnapshot");
        PublishList(Child(move,"Items"),"State.MoveSnapshot.Items");
        PublishList(Child(move,"Positions"),"State.MoveSnapshot.Positions");

        // Only the public panel moves when its PL rows appear.
        var audience=Child(state,"Public audience display");
        TakePart(audience,".ValueMultiDriver<float3>");
        var position=Components(Child(Child(system,"PackerUIStyle"),"Output:PublicPosition")).ElementAt(1);
        Set(Field(Field(position,"Data"),"Drive"),"Data",Id(Child(ui,"公開範囲"),"Position"));
        Entries(Child(sidebar,"public-gm visual"),"Components").AddRange(Components(audience));
        DropChild(item,"State");

        // The native save-time renderer computes this flag continuously.
        // Publish its driven field like the existing computed color variables.
        var render=Components(item).Single(c=>TypeOf(c,types).EndsWith(".ValueField<bool>"));
        var camera=Leaf(dv,prototype,"State.Camera.RenderAllowed",false);
        Entries(item,"Components").Remove(render);
        Entries(camera,"Components").Add(render);
        AddPart(camera,"DynamicField<bool>",("VariableName","TRPGItemPacker/State.Camera.RenderAllowed"),
            ("TargetField",Id(Field(render,"Data"),"Value")));
    }
    // Store the same theme -> BaseColor -> face chain in both formats.
    public void StyleButtons(string mode,double[] normal,double[] highlight,double[] press,double[] disabled) {
        var targets=new Dictionary<string,string>();
        void Style(D slot) {
            bool picker=Name(slot)=="ColorPicker";
            if(picker || Name(slot).StartsWith("uix-button--pe-")) {
                var button=Component(slot,".UIX.Button");
                var arc=Components(slot).Any(c=>TypeOf(c,types).EndsWith(".UIX.OutlinedArc"));
                var tint=arc ? Field(Component(slot,".UIX.OutlinedArc"),"FillColor")
                             : Field(Component(slot,".UIX.Image"),"Tint");
                Field(button,"BaseColor").Children["Data"]=tint["Data"];
                targets.Add(Text(tint["ID"]),Id(button,"BaseColor"));
                var entry=new D();
                Set(entry,"ID",NewId());
                void Add(string key,N value) {
                    var field=new D();
                    Set(field,"ID",NewId());
                    field.Children["Data"]=value;
                    entry.Children[key]=field;
                }
                Add("ColorDrive",tint["ID"]);
                Add("TintColorMode",new V(mode));
                foreach(var (key,rgba) in new[]{("NormalColor",normal),("HighlightColor",highlight),
                                                ("PressColor",press),("DisabledColor",disabled)}) {
                    var color=new L();
                    foreach(var channel in rgba) color.Children.Add(new V(channel));
                    color.Children.Add(new V("sRGB"));
                    Add(key,color);
                }
                Entries(button,"ColorDrivers").Add(entry);
                if(!arc && !picker) DropChild(slot,"Hover");
            }
            foreach(var child in Slots(slot)) Style(child);
        }
        Style(ui);
        foreach(var field in Dicts(Child(system,"Driver.Sidebar")))
            if(field.ContainsKey("Data") && field["Data"] is V v && v.Value is string id &&
               targets.TryGetValue(id,out var target)) Set(field,"Data",target);
    }
    public void Save(string path) {
        // Copy the finished logo, including its configured anchors, into every panel.
        var logo=Child(Child(Child(Child(ui,"操作パネル"),"Backdrop"),"Rear cover"),"trivrLogo");
        foreach(var name in new[]{"公開範囲","配置編集","ColorSubMenu"})
            Leaf(Child(Child(Child(ui,name),"Backdrop"),"Rear cover"),logo,"trivrLogo",true);
        // Only the Canvas is placed in item space. Layout and RectTransform
        // own every rectangle, regardless of the transforms in the template.
        void NormalizeColorUI(D slot,bool canvas=false) {
            var rotation=Entries(slot,"Rotation");
            for(int i=0;i<4;i++) rotation[i]=new V(i==3?1.0:0.0);
            if(!canvas) {
                SetPosition(slot);
                var scale=Entries(slot,"Scale");
                for(int i=0;i<3;i++) scale[i]=new V(1.0);
            }
            foreach(var child in Slots(slot)) NormalizeColorUI(child);
        }
        NormalizeColorUI(Child(ui,"ColorSubMenu"),true);
        PublishEditorSettings();
        BindDynamicVariables();
        OrganizePresentation();
        OrganizeRootVariables();
        ConsolidateAssets();
        var flux=Child(item,"Flux");
        ((L)system["Children"]).Children.AddRange(Slots(flux));
        DropChild(item,"Flux");
        RemoveLocalWriteTargets();
        ConfigureSlotDefaults(Field(tree,"Object"));
        using (var stream=File.Create(path)) DataTreeConverter.ToBRSON(tree,stream,9);
        Load(path);
    }
    void RemoveLocalWriteTargets() {
        // These native graphs write to this packer's space. Remove only the
        // ElementSource belonging to the writer, not the reader in the CV graph.
        foreach(var name in new[]{"Func.TogglePanel","Func.CV_userUIColorReadWrite","OnLoaded.WriteuserUIColor"}) {
            var graph=Slots(system).Single(s=>Name(s).Contains(">"+name+"<"));
            var writer=Components(Child(graph,"WriteDynamicValueVariable`1")).Single(c=>
                TypeOf(c,types).Contains(".Variables.WriteDynamicValueVariable<"));
            var target=Field(Field(writer,"Data"),"Target");
            var source=Slots(graph).Single(s=>Components(s).Any(c=>
                TypeOf(c,types).Contains(".ElementSource<") && Text(Field(c,"Data")["ID"])==Text(target["Data"])));
            Set(target,"Data",null);
            ((L)graph["Children"]).Children.Remove(source);
            var count=Slots(graph).Count();
            Set(Field(graph,"Name"),"Data",Name(graph).Replace($"({count+1} Nodes)",$"({count} Nodes)"));
        }
    }
    void OrganizePresentation() {
        var theme=Child(system,"Driver.Sidebar");
        const string suffix=" visual";
        var buttons=Slots(theme).Where(s=>Name(s).EndsWith(suffix))
            .ToDictionary(s=>"uix-button--pe-"+Name(s)[..^suffix.Length]);
        void Attach(D slot) {
            if(buttons.Remove(Name(slot),out var visual)) {
                DropChild(theme,Name(visual));
                // Preserve the checkbox, output and theme field IDs. Keep
                // the state and base color on the button, the ink on its label.
                Entries(slot,"Components").AddRange(Components(visual));
                Entries(slot,"Components").AddRange(Components(Child(visual,"Face")));
                var label=Child(slot,Name(slot).Substring("uix-button--".Length)+"-label");
                var ink=Child(visual,"Ink");
                var colors=Component(ink,".ValueMultiDriver<colorX>");
                var targets=Entries(colors,"Drives");
                if(targets.Count==1) {
                    var driver=Component(ink,".BooleanValueDriver<colorX>");
                    var target=Text(((D)targets[0])["Data"]);
                    if(Text(Field(driver,"TargetField")["Data"])!=Id(colors,"Value") ||
                       target!=Id(Component(label,".UIX.Text"),"Color"))
                        throw new InvalidDataException("Unexpected ink target: "+Name(slot));
                    Set(Field(driver,"TargetField"),"Data",target);
                    TakePart(ink,".ValueMultiDriver<colorX>");
                }
                Entries(label,"Components").AddRange(Components(ink));
            }
            foreach(var child in Slots(slot)) Attach(child);
        }
        Attach(ui);
        if(buttons.Count>0) throw new InvalidDataException("Missing button for "+buttons.Keys.First());

        // The backdrop order is constant, including after a duplicate.
        var backdrop=Child(Child(ui,"配置編集"),"Backdrop");
        var order=TakePart(backdrop,".ValueMultiDriver<long>");
        if(Text(((D)Entries(order,"Drives").Single())["Data"])!=Id(backdrop,"OrderOffset"))
            throw new InvalidDataException("Unexpected backdrop target");
        Field(backdrop,"OrderOffset").Children["Data"]=Field(order,"Value")["Data"];

        var controls=Child(Child(ui,"ColorSubMenu"),"Controls");
        var title=Child(theme,"title for native color panel");
        Entries(Child(Child(controls,"ColorPicker"),"Text"),"Components").AddRange(Components(title));
        DropChild(theme,Name(title));
        foreach(var state in new[]{"hover","press"}) {
            var skin=Child(theme,state+" for native color panel");
            DropChild(theme,Name(skin));
            Entries(Child(controls,"Color actions"),"Components").AddRange(Components(skin));
        }
        PublishTheme(theme);
        DropChild(system,"Driver.Sidebar");
        var children=((L)ui["Children"]).Children;
        // The public panel must update even while closed. The template's
        // color/edit layout graph is obsolete because both canvases are fixed.
        children.Add(Child(system,"PackerUIStyle"));
        DropChild(system,"PackerUIStyle");
        DropChild(system,"PackerColorLayout");
    }
    void PublishTheme(D theme) {
        // Resolve the template's field IDs after moving each button's visual
        // components. The resulting record has no shared list of UI targets.
        var dv=Child(item,"DV");
        var prototype=Child(Child(Child(item,"Assets"),"Sidebar icons"),"pipette");
        var targets=new Dictionary<string,string>();
        foreach(var (source,key) in new[]{("Normal button theme","OffFace"),("Active button theme","OnFace"),
                                         ("Text contrast","TextMain")}) {
            var colors=Component(Child(theme,source),".ValueMultiDriver<colorX>");
            var name="State.PanelColor."+key;
            var path="TRPGItemPacker/"+name;
            var variable=AddPart(Leaf(dv,prototype,name,false),"DynamicValueVariable<colorX>",("VariableName",path));
            variable.Children["Value"]=Field(colors,"Value");
            foreach(var target in Entries(colors,"Drives").Cast<D>()) targets.Add(Text(target["Data"]),path);
        }
        void Bind(D slot) {
            foreach(var c in Components(slot).ToList())
                foreach(var field in Field(c,"Data").Children.Values.OfType<D>())
                    if(field.ContainsKey("ID") && field["ID"] is V id && id.Value is string target && targets.Remove(target,out var path))
                        AddPart(slot,"DynamicValueVariableDriver<colorX>",("VariableName",path),("Target",target));
            foreach(var child in Slots(slot)) Bind(child);
        }
        Bind(ui);
        if(targets.Count>0) throw new InvalidDataException("Missing UI target for "+targets.Values.First());
    }
    void ConsolidateAssets() {
        var assets=Child(item,"Assets");
        var fonts=Child(assets,"Fonts");
        var providers=((L)tree["Assets"]).Children;
        IEnumerable<D> OfType(string suffix)=>providers.Cast<D>().Where(c=>TypeOf(c,types).EndsWith(suffix));
        // Both native chains use fonts already in the full UI chain.
        var fontId=Text(Component(Child(fonts,"UI font chain"),".FontChain")["ID"]);
        var oldChains=OfType(".FontChain").Select(c=>Text(Field(c,"Data")["ID"])).ToHashSet();
        foreach(var field in Dicts(item))
            if(field.TryGetDictionary("Font") is D font && font["Data"] is V v &&
               v.Value is string id && oldChains.Contains(id)) Set(font,"Data",fontId);
        void Keep(D slot,D provider) {
            Set(Field(Field(provider,"Data"),"persistent"),"Data",true);
            Entries(slot,"Components").Add(provider);
        }
        // Only three textures survive the legacy UI removal. Keep each
        // with its material. The reference audit rejects dangling IDs.
        foreach(var name in new[]{"QuadCrossMaterial","CollapseToggle","SliderMaterial"}) {
            var slot=Child(assets,name);
            var texture=Text(Field(Component(slot,".UnlitMaterial"),"Texture")["Data"]);
            Keep(slot,OfType(".StaticTexture2D").Single(c=>Text(Field(c,"Data")["ID"])==texture));
        }
        providers.Clear();
    }
    void BindDynamicVariables() {
        // The base record's unqualified names belong to the packer, even in
        // nested Redprint and SDK graphs. Preserve named spaces such as World.
        var space=Text(Field(Component(item,".DynamicVariableSpace"),"SpaceName")["Data"]);
        void Qualify(D field) {
            var name=Text(field["Data"]);
            // The template labels the PL results as Handout variables, but
            // their owning space is the packer. World supplies only the roles.
            if(name.StartsWith("Handout/Show.PL.")) name=name.Substring("Handout/".Length);
            if(name.Contains('/') && !name.StartsWith(space+"/")) return;
            var key=name.Substring(name.IndexOf('/')+1);
            // Translate only the fixed template's unprefixed keys.
            var scoped=key switch {
                "NodesSlot" or "RootSlot" => "Static."+key,
                "isPanelOpen" => "State.IsPanelOpen",
                "PanelColor.BG" => "State.PanelColor.Main",
                "isHiddenFromCamera" => "State.IsHiddenFromCamera",
                "canViewOnlyGM" => "State.CanViewOnlyGM",
                "Title" or "NameFullText" or "PanelSize" or "PanelCenterPosition" => "State."+key,
                _ when key.StartsWith("PanelColor.") || key.StartsWith("Show.PL.") => "State."+key,
                _ when key.StartsWith("State.") || key.StartsWith("Static.") || key.StartsWith("Config.") => key,
                _ => throw new InvalidDataException("Unclassified packer DV "+name)
            };
            Set(field,"Data",space+"/"+scoped);
        }
        IEnumerable<D> Parts(D slot) => Components(slot).Concat(Slots(slot).SelectMany(Parts));
        var parts=Parts(item).ToDictionary(c=>Text(Field(c,"Data")["ID"]));
        foreach(var c in parts.Values) {
            var type=TypeOf(c,types);
            var data=Field(c,"Data");
            if(type.EndsWith(".DynamicVariableSpace")) {
                Set(Field(data,"OnlyDirectBinding"),"Data",true);
            } else if(type.StartsWith("[FrooxEngine]FrooxEngine.Dynamic") &&
                      data.TryGetDictionary("VariableName") is D name) {
                Qualify(name);
            } else if(type.StartsWith("[ProtoFluxBindings]") &&
                      (type.Contains(".Variables.DynamicVariable") || type.Contains(".Variables.ReadDynamic") ||
                       type.Contains(".Variables.WriteDynamic"))) {
                // Inputs reference a GlobalValue. Reads and writes use a Path
                // input. Only the connected string is a DV name.
                var input=data.TryGetDictionary("VariableName") ?? Field(data,"Path");
                var source=parts[Text(input["Data"])];
                var sourceType=TypeOf(source,types);
                if(!sourceType.EndsWith(".GlobalValue<string>") && !sourceType.EndsWith(".ValueObjectInput<string>"))
                    throw new InvalidDataException("Expected a constant DV path for "+type);
                Qualify(Field(Field(source,"Data"),"Value"));
            }
        }
    }
    void OrganizeRootVariables() {
        var dv=Child(item,"DV");
        var prototype=Child(Child(Child(item,"Assets"),"Sidebar icons"),"pipette");
        // Move native providers with their original field IDs. The packed
        // record and the ResoLoop item must expose the same DV paths.
        void Collect(D source) {
            foreach(var c in Components(source).ToList()) {
                var data=Field(c,"Data");
                if(data.TryGetDictionary("VariableName") is not D field) continue;
                var path=Text(field["Data"]);
                if(!path.StartsWith("TRPGItemPacker/")) continue;
                var dest=Leaf(dv,prototype,path.Split('/')[1],false);
                Entries(source,"Components").Remove(c);
                Entries(dest,"Components").Add(c);
            }
        }
        var state=Child(dv,"State");
        Collect(Child(dv,"Static"));
        Collect(state);
        Collect(Child(dv,"UIColorList"));
        // TitleDrive references the original slot. Move it together with
        // the formatter and the NameFullText provider to preserve that ID.
        var nameDriver=Child(item,"NameDriver");
        TakePart(nameDriver,".DynamicVariableSpace");
        DropChild(item,"NameDriver");
        Set(Field(nameDriver,"Name"),"Data","State.NameFullText");
        ((L)dv["Children"]).Children.Add(nameDriver);
        var grs=Child(item,"GRSSystem");
        var grsSystem=Child(grs,"System");
        Collect(Child(Child(Child(grsSystem,"DV"),"State"),"IsShow"));
        DropChild(grsSystem,"DV");
        TakePart(grs,".DynamicVariableSpace");
        var control=Child(dv,"WorldDVControl");
        foreach(var pl in Slots(control)) Collect(pl);
        BindAudienceVisibility(dv,control,prototype);
        DropChild(state,"canView");

        // Keep the DV directory for variables, and the intact drivers in System.
        var children=((L)system["Children"]).Children;
        children.AddRange(Slots(state));
        children.Add(Child(dv,"UIColorList"));
        children.Add(control);
        foreach(var key in new[]{"Static","State","UIColorList","WorldDVControl"}) DropChild(dv,key);
        ((L)dv["Children"]).Children.Sort((a,b)=>StringComparer.Ordinal.Compare(Name((D)a),Name((D)b)));
    }
    void BindAudienceVisibility(D dv,D control,D prototype) {
        D Condition(string target,bool invert=false) {
            var condition=new D();
            Set(condition,"ID",NewId());
            foreach(var key in new[]{"Field","Invert"}) {
                var field=new D();
                Set(field,"ID",NewId());
                condition.Children[key]=field;
            }
            Set(Field(condition,"Field"),"Data",target);
            Set(Field(condition,"Invert"),"Data",invert);
            return condition;
        }

        // The native Any gate already includes the local GM and all eight
        // PL results. Public mode adds one unconditional path to the panel.
        var visible=Component(control,".MultiBoolConditionDriver");
        var restricted=Component(Child(dv,"State.CanViewOnlyGM"),".DynamicValueVariable<bool>");
        Entries(visible,"Conditions").Add(Condition(Id(restricted,"Value"),true));
        Set(Field(visible,"Target"),"Data",Id(Child(item,"Panel"),"Active"));

        // The warning and label depend on the saved choices across all PLs,
        // even if the current viewer is not a member of any of them.
        var slot=Leaf(dv,prototype,"State.HasSelectedPL",false);
        var any=AddPart(slot,"DynamicValueVariable<bool>",("VariableName","TRPGItemPacker/State.HasSelectedPL"),("Value",false));
        var selected=AddPart(slot,"MultiBoolConditionDriver",("Target",Id(any,"Value")),("Mode","Any"),("Conditions",null));
        Field(selected,"Conditions").Children["Data"]=new L();
        for(int i=1;i<=8;i++) {
            var pl=Child(control,i.ToString());
            var member=Text(Field(Component(pl,".DynamicValueVariableDriver<bool>"),"Target")["Data"]);
            var setting=Components(pl).Single(c=>TypeOf(c,types).EndsWith(".ValueField<bool>") &&
                Id(Field(c,"Data"),"Value")!=member);
            // Preserve the field ID used by the checkbox and the local All
            // gate. The saved choice and its per-viewer output share one slot.
            Entries(pl,"Components").Remove(setting);
            Entries(Child(dv,"State.Show.PL."+i),"Components").Add(setting);
            Entries(selected,"Conditions").Add(Condition(Id(Field(setting,"Data"),"Value")));
        }
    }
    void ConfigureSlotDefaults(D slot) {
        // Clear only Slot.Tag, preserving component tags such as DynamicImpulseReceiver.Tag.
        Set(Field(slot,"Tag"),"Data",null);
        foreach(var part in Components(slot)) {
            if(TypeOf(part,types).EndsWith("Editor",StringComparison.Ordinal) &&
               Field(part,"Data").TryGetDictionary("Undo") is D undo)
                Set(undo,"Data",true);
        }
        foreach(var child in Slots(slot)) ConfigureSlotDefaults(child);
    }
    void ConfigureSidebarButtons() {
        var settings=Child(system,"UI settings");
        var sidebar=Child(system,"Driver.Sidebar");
        var material=Component(Child(Child(item,"Assets"),"Button faces"),".UI_UnlitMaterial");
        var panels=new[]{Child(ui,"操作パネル"),Child(ui,"公開範囲"),Child(ui,"配置編集")};
        foreach(var button in panels.SelectMany(Slots)) {
            // Keep icon rendering on the same material as the button after a live update.
            foreach(var icon in Slots(button).Where(n=>Name(n)=="Icon" || Name(n)=="Submenu arrow"))
                Set(Field(Component(icon,".UIX.Image"),"Material"),"Data",Text(material["ID"]));
            var toggle=Components(button).SingleOrDefault(c=>TypeOf(c,types).EndsWith(".ButtonToggle"));
            if(toggle==null) continue;
            var key=Name(button).Substring("uix-button--pe-".Length);
            var visual=Child(sidebar,key+" visual");
            var display=Component(visual,".ValueMultiDriver<bool>");
            // The template already drives Face and Ink. Let CheckVisual own this driver.
            Entries(visual,"Components").RemoveAll(n=>TypeOf((D)n,types).EndsWith(".ValueCopy<bool>"));
            var target=Text(Field(Field(toggle,"Data"),"TargetValue")["Data"]);
            if(key!="placement") {
                var setting=Child(settings,key);
                // Move the original driver intact so its state and text references stay local.
                var label=Child(button,"pe-"+key+"-label");
                var driver=Components(setting).Single(c=>TypeOf(c,types).EndsWith(".BooleanValueDriver<string>"));
                Entries(setting,"Components").Remove(driver);
                Entries(label,"Components").Add(driver);
                var entry=new D();
                Set(entry,"ID",NewId());
                Set(entry,"Data",Id(Field(driver,"Data"),"State"));
                Entries(display,"Drives").Add(entry);
                var copies=Components(setting).Where(c=>TypeOf(c,types).EndsWith(".ValueCopy<bool>")).ToList();
                var adapter=copies.Select(c=>Field(c,"Data")).SingleOrDefault(d=>(bool)((V)Field(d,"WriteBack")["Data"]).Value);
                if(adapter!=null) {
                    if(Text(Field(adapter,"Target")["Data"])!=target) throw new InvalidDataException(key);
                    target=Text(Field(adapter,"Source")["Data"]);
                    Entries(setting,"Components").RemoveAll(n=>TypeOf((D)n,types).EndsWith(".ValueField<bool>"));
                }
                if(key.StartsWith("pl")) {
                    // The template supplies both the initial text and the two toggle labels.
                    var number=key.Substring(2);
                    var text=Field(driver,"Data");
                    var on="PL "+number+" ON";
                    var off="PL "+number+" OFF";
                    Set(Field(text,"TrueValue"),"Data",on);
                    Set(Field(text,"FalseValue"),"Data",off);
                    Set(Field(Component(label,".UIX.Text"),"Content"),"Data",
                        (bool)((V)Field(text,"State")["Data"]).Value ? on : off);
                    var control=Child(Child(Child(item,"DV"),"WorldDVControl"),number);
                    // The template stores PL5–8 in UI settings. Move the field with its
                    // original ID so the visibility condition keeps the same input.
                    if(adapter==null) {
                        var stored=Components(setting).Single(c=>TypeOf(c,types).EndsWith(".ValueField<bool>"));
                        if(Id(Field(stored,"Data"),"Value")!=target) throw new InvalidDataException(key);
                        Entries(setting,"Components").Remove(stored);
                        Entries(control,"Components").Insert(0,stored);
                    }
                }
                foreach(var c in copies) Entries(setting,"Components").Remove(c);
                if(!Components(setting).Any() && !Slots(setting).Any()) DropChild(settings,key);
            }
            // Preserve Enabled's ID, which is driven by the audience visibility controls.
            var check=AddPart(button,"UIX.Checkbox",("State",false),("TargetState",target),("CheckVisual",Id(display,"Value")));
            check.Children["Enabled"]=Field(Field(toggle,"Data"),"Enabled");
            Entries(button,"Components").Remove(toggle);
            Set(Field(Component(button,".UIX.Button"),"SendSlotEvents"),"Data",true);
        }
    }
    void AddReceivable() {
        var panel=Child(ui,"操作パネル");
        var sidebar=Child(system,"Driver.Sidebar");
        var icons=Child(Child(item,"Assets"),"Sidebar icons");
        var button=Child(panel,"uix-button--pe-grab");
        var visual=Child(sidebar,"grab visual");
        var icon=Child(icons,"hand");
        // Remap the button (including its label driver), visuals and icon together.
        var ids=new[]{button,visual,icon}.SelectMany(Definitions).ToDictionary(id=>id,id=>NewId());
        var grab=Component(item,".Grabbable");
        ids.Add(Id(grab,"Enabled"),Id(grab,"Receivable"));
        var receive=CopySlot(panel,button,"uix-button--pe-receivable",true,ids);
        var style=CopySlot(sidebar,visual,"receivable visual",true,ids);
        CopySlot(icons,icon,"receive",true,ids);

        var label=Child(receive,"pe-grab-label");
        Set(Field(label,"Name"),"Data","pe-receivable-label");
        var text=Component(label,".UIX.Text");
        Set(Field(text,"Size"),"Data",19.0);
        Set(Field(text,"Content"),"Data","Receive ON");
        var driver=Component(label,".BooleanValueDriver<string>");
        Set(Field(driver,"TrueValue"),"Data","Receive ON");
        Set(Field(driver,"FalseValue"),"Data","Receive OFF");
        var follow=Child(Child(panel,"uix-button--pe-follow"),"pe-follow-label");
        Set(Field(Component(follow,".UIX.Text"),"HorizontalAlign"),"Data","Center");

        var face=Component(Child(style,"Face"),".BooleanValueDriver<colorX>");
        foreach(var (name,key) in new[]{("Normal button theme","FalseValue"),("Active button theme","TrueValue")}) {
            var entry=new D();
            Set(entry,"ID",NewId());
            Set(entry,"Data",Id(face,key));
            Entries(Component(Child(sidebar,name),".ValueMultiDriver<colorX>"),"Drives").Add(entry);
        }
    }
    // Keep the engine's serialized component defaults. Each new leaf owns fresh IDs.
    D Leaf(D parent,D prototype,string name,bool keepComponents) {
        if(Slots(prototype).Any()) throw new InvalidDataException("Expected a leaf: "+name);
        return CopySlot(parent,prototype,name,keepComponents,null);
    }
    D CopySlot(D parent,D prototype,string name,bool keepComponents,Dictionary<string,string> ids) {
        if(Slots(parent).Any(s=>Name(s)==name))
            throw new InvalidDataException("Unexpected slot layout: "+name);
        using var buffer=new MemoryStream();
        DataTreeConverter.ToBRSON(prototype,buffer,1);
        buffer.Position=0;
        var slot=DataTreeConverter.LoadAuto(buffer);
        if(!keepComponents) ((L)Field(slot,"Components")["Data"]).Children.Clear();
        ids??=Definitions(slot).ToDictionary(id=>id,id=>NewId());
        foreach(var d in Dicts(slot)) {
            foreach(var key in d.Children.Keys.ToArray())
                if(d[key] is V v && v.Value is string s && ids.TryGetValue(s,out var id)) Set(d,key,id);
            if(d.ContainsKey("ParentReference")) Set(d,"ParentReference",NewId());
        }
        Set(Field(slot,"Name"),"Data",name);
        var rotation=((L)Field(slot,"Rotation")["Data"]).Children;
        for(int i=0;i<4;i++) rotation[i]=new V(i==3?1.0:0.0);
        ((L)parent["Children"]).Children.Add(slot);
        return slot;
    }
    public void SetVersion(string version,string displayName,string publishedAt) {
        var driver=Child(item,"NameDriver");
        var dv=Child(item,"DV");
        var prototype=Child(Child(Child(item,"Assets"),"Sidebar icons"),"pipette");
        var source=((L)Field(driver,"Components")["Data"]).Children;
        D Variable(string key)=>Components(driver).Single(c=>
            Field(c,"Data").TryGetDictionary("VariableName") is D field && Text(field["Data"])==key);
        Set(Field(Field(Variable("Version"),"Data"),"Value"),"Data",version);
        Set(Field(Field(Variable("NameFullText"),"Data"),"Value"),"Data",displayName);
        var formatter=Component(driver,".MultiValueTextFormatDriver");
        Set(Field(formatter,"Format"),"Data","{0} V{1}");
        var author=Variable("Autor");
        var authorId=Id(Field(author,"Data"),"Value");
        Entries(formatter,"Sources").RemoveAll(n=>Text(((D)n)["Data"])==authorId);
        source.Remove(author);
        // Move the two providers, keeping the field IDs used by the original formatter.
        foreach(var key in new[]{"ToolName","Version"}) {
            var variable=Variable(key);
            var name="Static."+key;
            Set(Field(Field(variable,"Data"),"VariableName"),"Data",name);
            var dest=Leaf(dv,prototype,name,false);
            source.Remove(variable);
            ((L)Field(dest,"Components")["Data"]).Children.Add(variable);
        }
        AddPart(Leaf(dv,prototype,"Static.PublishedAt",false),"DynamicValueVariable<string>",
            ("VariableName","Static.PublishedAt"),("Value",publishedAt));
        Set(Field(item,"Name"),"Data",displayName);
        var scale=((L)Field(item,"Scale")["Data"]).Children;
        for(int i=0;i<3;i++) scale[i]=new V(1.0);
        foreach(var mode in new[]{"OpenPanel","ClosePanel"}) {
            var title=Child(Child(Child(item,"Panel"),mode),"Title");
            Set(Field(Component(title,".TextRenderer"),"NullText"),"Data",displayName);
        }
    }
    public void AddLogo(string url,bool preserve,bool flip,bool interactive) {
        var assets=Child(item,"Assets");
        var icon=Child(Child(assets,"Sidebar icons"),"pipette");
        var provider=Leaf(assets,icon,"trivrLogo",true);
        Field(Component(provider,".StaticTexture2D"),"URL").Children["Data"]=new V(new Uri(url));
        var panel=Child(ui,"操作パネル");
        var rear=Child(Child(panel,"Backdrop"),"Rear cover");
        var slot=Leaf(rear,Child(Child(panel,"uix-button--pe-camera"),"Icon"),"trivrLogo",true);
        var image=Component(slot,".UIX.Image");
        Set(Field(image,"Sprite"),"Data",Text(Component(provider,".SpriteProvider")["ID"]));
        // Render after the back cover with a separate depth bias, retaining
        // depth testing so objects in front still occlude the logo.
        var material=Component(Leaf(assets,Child(assets,"Toolbar back"),"trivrLogo material",true),".UI_UnlitMaterial");
        Set(Field(material,"ZWrite"),"Data","Off");
        Set(Field(material,"OffsetFactor"),"Data",-1f);
        Set(Field(material,"OffsetUnits"),"Data",-16f);
        Set(Field(material,"RenderQueue"),"Data",3010);
        Set(Field(image,"Material"),"Data",Text(material["ID"]));
        Set(Field(image,"PreserveAspect"),"Data",preserve);
        Set(Field(image,"FlipHorizontally"),"Data",flip);
        Set(Field(image,"InteractionTarget"),"Data",interactive);
    }
    public void Canvas(string name,double[] scale,double[] size,double[] position) {
        var slot=Child(ui,name);
        if(position!=null && position.Length==3) SetPosition(slot,position[0],position[1],position[2]);
        var local=(L)Field(slot,"Scale")["Data"];
        var dimensions=(L)Field(Component(slot,".UIX.Canvas"),"Size")["Data"];
        for(int i=0;i<3;i++) local.Children[i]=new V(scale[i]);
        for(int i=0;i<2;i++) dimensions.Children[i]=new V(size[i]);
    }
    public void RoundSprites(double size) {
        var icons=Child(Child(item,"Assets"),"Sidebar icons");
        var fill=Child(icons,"round-fill");
        var sprite=Component(fill,".SpriteProvider");
        Set(Field(sprite,"FixedSize"),"Data",size);
        Set(Field(Component(Child(icons,"round-border"),".SpriteProvider"),"FixedSize"),"Data",size);
    }
    public void TextSize(string[] path,double size) {
        Set(Field(Component(path.Aggregate(ui,Child),".UIX.Text"),"Size"),"Data",size);
    }
    public void SetHelp(string text,double lineHeight) {
        var help=Child(Child(ui,"ColorSubMenu"),"Color setting help");
        var c=Field(Components(help).Single(x=>TypeOf(x,types).EndsWith(".UIX.Text")),"Data");
        Set(Field(c,"Content"),"Data",text);
        Set(Field(c,"LineHeight"),"Data",(double)(float)lineHeight);
    }
    public void Icon(string group,string name,string url) {
        var slot=Child(Child(Child(item,"Assets"),group),name);
        var texture=Components(slot).Single(x=>TypeOf(x,types).EndsWith(".StaticTexture2D"));
        Field(Field(texture,"Data"),"URL").Children["Data"]=new V(new Uri(url));
    }
    D Component(D slot,string suffix) => Field(Components(slot).Single(x=>TypeOf(x,types).EndsWith(suffix)),"Data");
    void Pair(D slot,string key,double x,double y) {
        var list=(L)Field(Component(slot,".UIX.RectTransform"),key)["Data"];
        list.Children[0]=new V(x); list.Children[1]=new V(y);
    }
    public void Rect(string[] path,string key,double[] xy) {
        if(!new[]{"AnchorMin","AnchorMax","OffsetMin","OffsetMax"}.Contains(key))
            throw new InvalidDataException(key);
        Pair(path.Aggregate(ui,Child),key,xy[0],xy[1]);
    }
    D LayoutParent(string[] path) => path.SkipLast(1).Aggregate(ui,Child);
    D LayoutSlot(string[] path) {
        // Keep the engine's RectTransform fields and fresh IDs for each group.
        var group=Leaf(LayoutParent(path),layoutIcon,path.Last(),true);
        Entries(group,"Components").RemoveAll(n=>!TypeOf((D)n,types).EndsWith(".UIX.RectTransform"));
        return group;
    }
    public void LayoutGroup(string[] path,bool vertical,double spacing,double x,double top,double bottom) {
        AddPart(LayoutSlot(path),vertical?"UIX.VerticalLayout":"UIX.HorizontalLayout",
            ("PaddingLeft",x),("PaddingRight",x),("PaddingTop",top),("PaddingBottom",bottom),
            ("Spacing",spacing),("HorizontalAlign","Center"),("VerticalAlign",vertical?"Top":"Middle"),
            ("ForceExpandWidth",vertical),("ForceExpandHeight",!vertical));
    }
    public void GridGroup(string[] path,double[] cellSize,double[] spacing,bool expand,bool preserve) {
        var grid=AddPart(LayoutSlot(path),"UIX.GridLayout",("CellSize",null),("Spacing",null),
            ("HorizontalAlign","Center"),("VerticalAlign","Top"),
            ("ExpandWidthToFit",expand),("PreserveAspectOnExpand",preserve));
        void Vector(string key,double[] xy) {
            var pair=new L();
            pair.Children.Add(new V(xy[0]));
            pair.Children.Add(new V(xy[1]));
            Field(grid,key).Children["Data"]=pair;
        }
        Vector("CellSize",cellSize);
        Vector("Spacing",spacing);
    }
    public void PlaceControl(string[] path,int index) {
        var parent=LayoutParent(path);
        var slot=Slots(parent).SingleOrDefault(n=>Name(n)==path.Last());
        if(slot==null) {
            // Move the original slot intact: native events and Flux target its field IDs.
            var canvas=Child(ui,path.First());
            slot=Child(canvas,path.Last());
            ((L)canvas["Children"]).Children.Remove(slot);
            ((L)parent["Children"]).Children.Add(slot);
        }
        // Layout follows sibling order, including when controls predate the rows.
        Set(Field(slot,"OrderOffset"),"Data",(index+1)*100000000L);
    }
    public void Metrics(string[] path,double minWidth,double width,double flex,double minHeight,double height,
                        double flexHeight,bool useZeroMetrics) {
        AddPart(path.Aggregate(ui,Child),"UIX.LayoutElement",("MinWidth",minWidth),("PreferredWidth",width),
            ("FlexibleWidth",flex),("MinHeight",minHeight),("PreferredHeight",height),
            ("FlexibleHeight",flexHeight),("UseZeroMetrics",useZeroMetrics));
    }
    public void BindAudience() {
        var group=Child(Child(Child(ui,"公開範囲"),"Controls"),"Audience");
        var display=Child(Child(item,"State"),"Public audience display");
        var drives=Entries(Component(display,".ValueMultiDriver<bool>"),"Drives");
        var members=Slots(Child(group,"PL grid"))
            .Concat(Slots(group).Where(s=>Name(s).StartsWith("pe-public-"))).ToList();
        var ids=members.Select(s=>Id(s,"Active")).ToHashSet();
        var active=drives.Cast<D>().Where(e=>ids.Contains(Text(e["Data"]))).ToList();
        if(active.Count!=10) throw new InvalidDataException("Unexpected audience visibility drivers");
        foreach(var s in members) Set(Field(s,"Active"),"Data",true);
        Set(Field(group,"Active"),"Data",false);
        Set(active[0],"Data",Id(group,"Active"));
        foreach(var entry in active.Skip(1)) drives.Remove(entry);
    }
    static bool Body(D n) => !Name(n).StartsWith("Meta:") && !Name(n).StartsWith("Assets:");
    static bool IsPort(D n) => Name(n).StartsWith("Input:") || Name(n).StartsWith("Output:");
    static IEnumerable<D> Dicts(D d) => new[]{d}.Concat(d.EnumerateTree().OfType<D>()).Distinct();
    static bool IsId(string key) => key=="ID" || key.EndsWith("-ID");
    static IEnumerable<string> Definitions(D n) => Dicts(n).SelectMany(d=>d.Children)
        .Where(e=>IsId(e.Key) && e.Value is V v && v.Value is string).Select(e=>Text(e.Value));
    long TypeIndex(string type,D source) {
        int ix=types.FindIndex(x=>Text(x)==type);
        if(ix>=0) return ix;
        types.Add(new V(type));
        if(Field(source,"TypeVersions").ContainsKey(type))
            Field(tree,"TypeVersions").Children[type]=Field(source,"TypeVersions")[type];
        return types.Count-1;
    }
    public void Module(string file,string name,bool modified) {
        var sdk=Load(file);
        var st=((L)sdk["Types"]).Children;
        var original=Child(system,name);
        var old=Slots(original).Where(Body).ToList();
        var compiled=Slots(Child(Field(sdk,"Object"),"Flux")).Single();
        var nodes=Slots(compiled).Where(Body).ToList();
        var ports=old.Where(IsPort).ToDictionary(Name);
        foreach(var key in name switch {
            "PackerEditor"=>new[]{"RecordNativeUndo","Selected","SelectedMinOffsets","SelectedMaxOffsets","UndoItems","UndoPositions"},
            "PackerPlacementScale"=>new[]{"ResetScale"},
            "PackerUI"=>new[]{"ResetPlacement","PL1","PL2","PL3","PL4","PL5","PL6","PL7","PL8"},
            "PackerUIStyle"=>new[]{"DarkInk","LightInk","PublicWidth"},
            _=>Array.Empty<string>()
        })ports.Remove("Input:"+key);
        if(modified && (name=="PackerUI" || name=="PackerUIStyle")) ports.Remove("Input:GM");
        if(name=="PackerEditor" && modified) {
            // No separate hit plane is needed on the receiver mesh.
            ports.Remove("Output:HitPosition");
            ports.Remove("Output:HitSize");
            ports.Remove("Output:CountText");
            ports.Remove("Output:Status");
            ports.Remove("Output:WorkPosition");
            ports.Remove("Output:WorkRotation");
            ports.Remove("Output:WorkScale");
        }
        if(name=="PackerUIStyle" && modified) {
            ports.Remove("Input:[Elem]Root");
            ports.Remove("Output:PublicPL");
            foreach(var key in new[]{"OffFace","OnFace","BodyInk","LineInk"}) ports.Remove("Output:"+key);
            for(int i=1;i<=8;i++) {
                ports.Remove("Input:PL"+i);
                ports.Remove("Output:DisplayPL"+i);
            }
        }
        var expectedPorts=ports.Keys.ToHashSet();
        if(name=="PackerEditor") expectedPorts.Add("Output:NoGMAlert");
        if(name=="PackerUI") expectedPorts.UnionWith(new[]{"Output:FollowCleanup","Input:BodyGrab","Input:[Elem]Template"});
        if(!expectedPorts.SetEquals(nodes.Where(IsPort).Select(Name)))
            throw new InvalidDataException(name+" changed its ports. Update the native template and bindings together.");
        if(!modified) {
            // Retain engine-created proxies, caches, and the saved node layout.
            if(old.Count!=nodes.Count) throw new InvalidDataException(name+" node count mismatch");
            for(int i=0;i<old.Count;i++){
                var actual=Components(old[i]).Select(c=>TypeOf(c,types));
                var expected=Components(nodes[i]).Select(c=>TypeOf(c,st)).ToArray();
                if(Name(old[i])!=Name(nodes[i]) || !actual.Take(expected.Length).SequenceEqual(expected))
                    throw new InvalidDataException(name+" mismatch at node "+i);
            }
            return;
        }
        // Each SDK file has its own local ID space. Rebase the whole graph at once.
        var ids=nodes.SelectMany(Definitions).ToDictionary(id=>id,id=>NewId());
        foreach(var slot in nodes) {
            if(Slots(slot).Any()) throw new InvalidDataException("Nested SDK graph: "+name);
            foreach(var d in Dicts(slot)) {
                foreach(var key in d.Children.Keys.ToArray()) {
                    if(d[key] is V v && v.Value is string s && Guid.TryParseExact(s,"D",out _)) {
                        if(key=="ParentReference") continue;
                        if(!ids.TryGetValue(s,out var next)) throw new InvalidDataException("External SDK reference "+s);
                        Set(d,key,next);
                    }
                    if(key=="persistant-ID" || key=="Persistant-ID") {
                        var k=key.Replace("ant-ID","ent-ID");
                        d.Children[k]=d[key]; d.Remove(key);
                        if(((V)d[k]).Value==null) Set(d,k,NewId());
                    }
                }
            }
            Set(slot,"ParentReference",NewId());
            var rotation=(L)Field(slot,"Rotation")["Data"];
            if(rotation.Children.All(n=>Convert.ToDouble(((V)n).Value)==0)) rotation.Children[3]=new V(1.0);
            foreach(var c in Components(slot)) {
                string type=TypeOf(c,st);
                Set(c,"Type",TypeIndex(type,sdk));
                if(type.EndsWith(".DynamicTypeVariable")) {
                    var field=Field(Field(c,"Data"),"Value");
                    var i=Convert.ToInt32(((V)field["Data"]).Value);
                    Set(field,"Data",TypeIndex(Text(st[i]),sdk));
                }
            }
            if(IsPort(slot)){
                if(name=="PackerEditor" && Name(slot)=="Output:NoGMAlert") {
                    var alert=Child(ui,"NoGMAlert");
                    Set(Field(Field(Components(slot).ElementAt(1),"Data"),"Drive"),"Data",Id(alert,"Active"));
                    continue;
                }
                if(name=="PackerUI" && Name(slot)=="Input:[Elem]Template"){
                    var template=Child(Child(system,"Templates"),"Follow template");
                    Set(Field(Field(Components(slot).ElementAt(1),"Data"),"Reference"),"Data",Text(template["ID"]));
                    continue;
                }
                if(name=="PackerUI" && Name(slot)=="Input:BodyGrab"){
                    var source=Field(Component(system,".ReferenceField<[FrooxEngine]FrooxEngine.Grabbable>"),"Reference");
                    Set(Field(Field(Components(slot).ElementAt(1),"Data"),"Reference"),"Data",Text(source["ID"]));
                    continue;
                }
                if(name=="PackerUI" && Name(slot)=="Output:FollowCleanup"){
                    var target=Field(Component(system,".DestroyProxy"),"DestroyTarget");
                    Set(Field(Field(Components(slot).ElementAt(1),"Data"),"Drive"),"Data",Text(target["ID"]));
                    continue;
                }
                var before=ports[Name(slot)];
                var link=Name(slot).StartsWith("Input:") ? "Reference" : "Drive";
                var from=Components(before).ElementAt(1);
                var to=Components(slot).ElementAt(1);
                if(TypeOf(from,types)!=TypeOf(to,types)) throw new InvalidDataException("Port type changed: "+Name(slot));
                Field(Field(to,"Data"),link).Children["Data"]=Field(Field(from,"Data"),link)["Data"];
            }
        }
        if(name=="PackerPanelRefresh") {
            D Trigger(IEnumerable<D> graph) => Field(Field(Components(graph.Single(c=>Name(c)=="DynamicImpulseReceiver")).First(),"Data"),"OnTriggered");
            Trigger(nodes).Children["Data"]=Trigger(old)["Data"];
        }
        var children=((L)original["Children"]).Children;
        children.RemoveAll(x=>Body((D)x));
        children.AddRange(nodes);
    }
}
