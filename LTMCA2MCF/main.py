from mcrcon import MCRcon

CMD_SETBLOCK = 1


with open("/home/default/Projects/mcsdf/paste_commands_2025-02-08_11-36-01_01.mcfunction") as file:
    rawl=file.readlines()

parl=[]

for i in rawl:
    c = i.strip().split(' ')
    parl.append(c)

cmdl=[]

for i in parl:
    match i[0]:
        case "setblock":
            pos=(int(i[1]),int(i[2]),int(i[3]))
            props = {}
            if '[' in i[4]:
                ci = i[4].index("[")
                block = i[4][:ci]
                propstr = i[4][ci+1:-1]
                for j in propstr.split(','):
                    key,value = j.split('=',1)
                    props[key] = value
            else:
                block = i[4]
            cmdl.append((CMD_SETBLOCK,pos,block,props))

wl=[]
def warn(b):
    global wl
    if b not in wl:
        wl.append(b)
        print(f"Warn: {b} not proccess")
cvtl=[]

for i in cmdl:
    match i[0]:
        case CMD_SETBLOCK:
            _,rpos,rblk,rprops = i
            block = None
            meta = 0
            match rblk:
                case "minecraft:oak_log":
                    block = "minecraft:log"
                    if "axis" in rprops:
                        match rprops['axis']:
                            case 'y': meta = 0
                            case 'x': meta = 4
                            case 'z': meta = 8
                case "minecraft:short_grass":
                    #block = "minecraft:tallgrass"
                    meta = 0
                case "minecraft:oak_leaves":
                    #block = "minecraft:leaves"
                    meta = 0
                case "minecraft:dandelion":
                    block = "minecraft:yellow_flower"
                    meta = 0
                case "minecraft:azure_bluet":
                    block = "minecraft:red_flower"
                    meta = 3
                case "minecraft:dandelion":
                    block = "minecraft:yellow_flower"
                    meta = 0
                case "minecraft:grass_block":
                    block = "minecraft:grass"
                    meta = 0
                case "minecraft:light_gray_stained_glass_pane":
                    block = "minecraft:stained_glass_pane"
                    meta = 8
                case "minecraft:oak_fence":
                    block = "minecraft:fence"
                    meta = 0
                case "minecraft:cobblestone_stairs":
                    block = "minecraft:stone_stairs"
                    meta = 0
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                    
                case "minecraft:cobblestone_slab":
                    block = "minecraft:stone_slab"
                    meta = 0
                case "minecraft:bricks":
                    block = "minecraft:brick_block"
                    meta = 0
                case "minecraft:stone_bricks":
                    block = "minecraft:stonebrick"
                    meta = 0
                case "minecraft:oak_planks":
                    block = "minecraft:planks"
                    meta = 0
                case "minecraft:oak_pressure_plate":
                    block = "minecraft:wooden_pressure_plate"
                    meta = 0
                case "minecraft:brick_stairs":
                    block = "minecraft:brick_stairs"
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                case "minecraft:red_tulip":
                    block = "minecraft:red_flower"
                    meta = 4
                case "minecraft:pink_tulip":
                    block = "minecraft:red_flower"
                    meta = 7
                case "minecraft:jungle_stairs":
                    block = "minecraft:jungle_stairs"
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                case "minecraft:brown_carpet":
                    block = "minecraft:carpet"
                    meta = 12
                case "minecraft:oak_door":
                    block = "minecraft:wooden_door"
                    meta = 0
                case "minecraft:jungle_slab":
                    block = "minecraft:wooden_slab"
                    meta = 3
                    match rprops.get("type"):
                        case "bottom":
                            meta += 0
                        case "top":
                            meta += 8
                        case "double":
                            spl = block.split(':')
                            block = f"{spl[0]}:double_{spl[1]}"
                            meta = 0
                case "minecraft:brown_stained_glass_pane":
                    block = "minecraft:stained_glass_pane"
                    meta = 12
                case "minecraft:oak_slab":
                    block = "minecraft:wooden_slab"
                    meta = 0
                    match rprops.get("type"):
                        case "bottom":
                            meta += 0
                        case "top":
                            meta += 8
                        case "double":
                            spl = block.split(':')
                            block = f"{spl[0]}:double_{spl[1]}"
                            meta = 0
                case "minecraft:oak_trapdoor":
                    block = "minecraft:trapdoor"
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                case "minecraft:oak_staris":
                    block = "minecraft:oak_staris"
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                case "minecraft:red_carpet":
                    block = "minecraft:carpet"
                    meta = 14
                case "minecraft:oak_fence_gate":
                    block = "minecraft:fence_gate"
                    match rprops.get("facing"):
                        case "east":
                            meta = 0
                        case "west":
                            meta = 1
                        case "south":
                            meta = 2
                        case "north":
                            meta = 3
                case "minecraft:melon":
                    block = "minecraft:melon_block"
                    meta = 0
                case "minecraft:orange_tulip":
                    block = "minecraf:red_flower"
                    meta = 5
                case "minecraft:stone_brick_slab":
                    block = "minecraft:stone_slab"
                    meta = 5
                    match rprops.get("type"):
                        case "bottom":
                            meta += 0
                        case "top":
                            meta += 8
                        case "double":
                            spl = block.split(':')
                            block = f"{spl[0]}:double_{spl[1]}"
                            meta = 0
                case "minecraft:stone_brick_staris":
                    block = "minecraft:stone_staris"
                    if rprops.get("half") == "top": meta = 4
                    else: meta = 0
                    match rprops.get("facing"):
                        case "east":
                            meta += 0
                        case "west":
                            meta += 1
                        case "south":
                            meta += 2
                        case "north":
                            meta += 3
                case "minecraft:tall_grass":
                    block = "minecraf:tallgrass"
                    meta = 5
                case _:
                    #block = rblk
                    if rblk in [
##                        "minecraft:oxeye_daisy",
##                        "minecraft:poppy",
##                        "minecraft:tall_grass",
                        "minecraft:cobblestone",
                        "minecraft:cobblestone_wall",
                        "minecraft:flower_pot",
                        "minecraft:glass_pane",
                        "minecraft:redstone_torch",
                        "minecraft:stone_pressure_plate",
                        "minecraft:note_book",
                    ]: block = rblk
                    else: warn(rblk)
            if block != None:
                cvtl.append(f"sudo Default setblock {i[1][0]} {i[1][1]} {i[1][2]} {block} {meta}")

print(f"{len(cvtl)} instruction")
input("Press Enter to start.")
with MCRcon("phicomm-2.lan","Default",26011) as mcr:
    for i in cvtl:
        resp = mcr.command(i)
        print(i)
