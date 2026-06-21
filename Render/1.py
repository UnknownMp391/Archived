import pygame,math,pprint,time
from lxml import etree

class PageXMLParser:
	STATE_ROOT = 0
	STATE_UNKW = -1
	STATE_PAGE = 1
	STATE_TEXT = 2
	def __init__(self,tree,raw_path = None):
		self.raw_path = raw_path
		self.tree = tree
		self.init()
	@classmethod
	def from_file(cls,file):
		return cls(etree.parse(file),file)
	def reparse(self):
		self.init()
		self.parse(True)
	def init(self):
		self.view_proportion = (16, 9)
		self.view_font_scale_factor = 1
		self.view_scale_base = 1
		self.view_default_bitmap_color = (0,0,0)
		self.tab_size = 4
		self.pages = []
		self.meta_name = ""
		self.meta_authors = []
		self.background = []
		self.overlay = []
		self.view_ratio = self.view_proportion[0] / self.view_proportion[1]
		self.virtual_size = (self.view_proportion[0] * self.view_scale_base, self.view_proportion[1] * self.view_scale_base) 
		self.fonts = []
		self.rendered = False
	def parse(self,force=False):
		if self.rendered and not force:
			return
		if force:
			if self.raw_path:
				self.tree = etree.parse(self.raw_path)
		#Parse meta
		name = self.tree.xpath("/document/meta/name[last()]")
		if name is not None:
			name = name[0]
			if name is not None:
				name = name.text
				if name:
					name = name.strip()
					if name:
						self.meta_name = name
		authors = self.tree.xpath("/document/meta/author")
		for author in authors:
			author = author.text
			if author:
				author = author.strip()
				if author:
					self.meta_authors.append(author)
		views = self.tree.xpath("/document/meta/view")
		for view in views:
			for key,value in view.attrib.items():
				if value:
					match key:
						case "screenProportion":
							prop = value.split(":")
							prop = (int(prop[0]), int(prop[1]))
							self.view_proportion = prop
							self.view_ratio = self.view_proportion[0] / self.view_proportion[1]
						case "fontScaleFactor":
							if value[-1] == "%":
								factor = float(value[:-1])/100
							else:
								factor = float(value)
								if factor < 0:
									factor = 1/(-factor)
							self.view_font_scale_factor = factor
						case "scaleBase":
							base = float(value)
							if base < 0:
								base = 1/(-factor)
							self.view_scale_base = base
							self.virtual_size = (self.view_proportion[0] * self.view_scale_base, self.view_proportion[1] * self.view_scale_base) 
						case "defaultBitmapColor":
							if len(value) == 3:
								r = g = b = int(value[1:3],base=16) % 256
							else:
								r = int(value[1:3],base=16) % 256
								g = int(value[3:5],base=16) % 256
								b = int(value[5:7],base=16) % 256
							self.view_default_bitmap_color = (r,g,b)
						case "tabSize":
							size = float(value)
							self.view_tab_size = size
		fonts = self.tree.xpath("/document/meta/font")
		for font in fonts:
			name = font.attrib.get("name","")
			if name:
				regular = font.attrib.get("regular","")
				if regular:
					bold = font.attrib.get("bold",None)
					italic = font.attrib.get("italic",None)
					both = font.attrib.get("both",None)
					self.fonts.append({"name": name, "regular": regular, "bold": bold, "italic": italic, "both": both}) 
		#parse data
		self.style_stack = [{
			"color": (255, 255, 255),
			"font": "Arial",
			"fontSize": 16,
			"fontBold": False,
			"fontItalic": False,
			"adjust": "",
			"alpha": 1.0
		}]
		root = self.tree.xpath("/document")[0]
		self.parse_element(root)
		self.rendered = True
	def parse_element(self,element,state = None):
		if state == None:
			state = self.STATE_ROOT
		style_stack = self.style_stack
		subelement = bool(len(element))
		match element.tag:
			case "document":
				#print("Document")
				for node in element:
					result = self.parse_element(node)	  
			case "style":
				#print("Style")
				if subelement:
					style_layer = {}
				else:
					style_layer = style_stack[-1]
				for key, value in element.attrib.items():
					#print(" ",key,value)
					match key:
						case "color":
							if len(value) == 3:
								r = g = b = int(value[1:3],base=16) % 256
							else:
								r = int(value[1:3],base=16) % 256
								g = int(value[3:5],base=16) % 256
								b = int(value[5:7],base=16) % 256
							value = (r,g,b)
						case _:
							if value[-1] == "%":
								value = type(style_stack[0][key])(float(value[:-1]) / 100)
							else:
								value = type(style_stack[0][key])(value)
					style_layer[key] = value
				if subelement:
					style_stack.append(style_layer)
					result = []
					for node in element:
						result.append(self.parse_element(node,state=state))
					style_stack.pop()
					return result
			case "page":
				#print("Page")
				if state != self.STATE_ROOT:
					raise Exception(f"Component page must in root! In {state}")
				if subelement:
					components = []
					for node in element:
						result = self.parse_element(node,self.STATE_PAGE)
						if result:
							if type(result) == list:
								components.extend(result)
							else:
								components.append(result)
					self.pages.append([components,self.background,self.overlay])
				else:
					self.pages.append([[],self.background,self.overlay])
			case "background":
				#print("Background")
				if state != self.STATE_ROOT:
					raise Exception(f"Component background must in root! In {state}")
				if subelement:
					components = []
					for node in element:
						result = self.parse_element(node,self.STATE_PAGE)
						if result:
							if type(result) == list:
								components.extend(result)
							else:
								components.append(result)
					self.background = components
				else:
					self.background = []
			case "overlay":
				#print("Overlay")
				if state != self.STATE_ROOT:
					raise Exception(f"Component overlay must in root! In {state}")
				if subelement:
					components = []
					for node in element:
						result = self.parse_element(node,self.STATE_PAGE)
						if result:
							if type(result) == list:
								components.extend(result)
							else:
								components.append(result)
					self.overlay = components
				else:
					self.overlay = []
			case "text" | "bold" | "italic" | "br" | "tab" | "space":
				#print("Text",element.text)
				match element.tag:
					case "text":
						if state != self.STATE_PAGE:
							raise Exception("Component text must in page!")
					case "br" | "tab" | "space":
						if state != self.STATE_TEXT:
							raise Exception("Component br,tab,space must in page!")
					case "bold":
						if state != self.STATE_TEXT:
							raise Exception("Component bold must in text!")
						style_stack.append({"fontBold": True})
					case "italic":
						if state != self.STATE_TEXT:
							raise Exception("Component italic must in text!")
						style_stack.append({"fontItalic": True})
				match element.tag:
					case "text" | "bold" | "italic":
						content = []
						first = True
						if element.text:
							content.append(self.new_text_part(element.text.lstrip().rstrip("\n\r\t")))
						for node in element:
							result = self.parse_element(node,self.STATE_TEXT)
							if result:
								content.extend(result)
							tail = node.tail.lstrip().rstrip("\n\r\t") if node.tail else ""
							if tail:
								content.append(self.new_text_part(tail))
					case "br":
						result = [self.new_text_part("\n")]
					case "tab":
						result = [self.new_text_part("\t")]
					case "space":
						result = [self.new_text_part(" ")]
				match element.tag:
					case "text":
						x = element.attrib.get("x",0)
						y = element.attrib.get("y",0)
						x, y = self.parse_rect(x,y)
						adjust = element.attrib.get("adjust",None)
						if adjust == None:
							adjust = self.style_get("adjust")
						else:
							adjust = adjust.lower()
						result = {"type": "text","content": content,"position": (x, y),"adjust": adjust,"alpha":self.style_get("alpha")}
					case "bold":
						result = content
						style_stack.pop()
					case "italic":
						result = content
						style_stack.pop()
				return result
			case "image":
				#print("Image")
				src = element.attrib.get("src")
				if src:
					x = element.attrib.get("x",0)
					y = element.attrib.get("y",0)
					x, y = self.parse_rect(x,y)
					width = element.attrib.get("width",0)
					height = element.attrib.get("height",0)
					width, height = self.parse_rect(width,height,False)
					adjust = element.attrib.get("adjust",None)
					if adjust == None:
						adjust = self.style_get("adjust")
					else:
						adjust = adjust.lower()
					result = {"type": "image",'src': src,"size": (width,height),"position": (x, y),"adjust": adjust,"alpha":self.style_get("alpha")}
					return result
	def new_text_part(self,text):
		return {
			"text": text,
			"font": self.style_get("font"),
			"size": self.style_get("fontSize"),
			"bold": self.style_get("fontBold"),
			"italic": self.style_get("fontItalic"),
			"color": self.style_get("color"),
		}
	def style_get(self,key):
		layers = len(self.style_stack) - 1
		while layers >= 0:
			layer = self.style_stack[layers]
			if key in layer:
				return layer[key]
			layers -= 1
		return None
	def parse_rect(self,x=None,y=None,proc = True):
		if x:
			if x[-1] == "%":
				x = float(x[:-1]) / 100
			else:
				x = float(x) / self.virtual_size[0]
			if proc and x < 0:
				x += 1
		if y:
			if y[-1] == "%":
				y = float(y[:-1]) / 100
			else:
				y = float(y) / self.virtual_size[1]
			if proc and y < 0:
				y += 1
		x = x - int(x) * int(proc)
		y = y - int(y) * int(proc)
		return x, y
class PXMLRender:
	def __init__(self,parser,screen):
		parser.parse()
		self.parser = parser
		self.init()
	@staticmethod
	def get_target_size(size,proportion):
		screen_ratio = size[0] / size[1]
		target_ratio = proportion[0] / proportion[1]
		if screen_ratio > target_ratio:
			return round(size[1] * target_ratio),size[1]
		else:
			return size[0],round(size[0] / target_ratio)
	@staticmethod
	def get_start(target,screen):
		return screen[0] // 2 - target[0] // 2, screen[1] // 2 - target[1] // 2
	def reload(self):
		self.parser.reparse()
		self.init()
	def init(self):
		self.virtual_size = self.parser.virtual_size
		self.bitmap_color = self.parser.view_default_bitmap_color
		self.proportion = self.parser.view_proportion
		self.ratio = self.parser.view_ratio
		self.font_scale = self.parser.view_font_scale_factor
		self.tab_size = self.parser.view_tab_size
		self.pages = self.parser.pages
		self.length = len(self.pages)
		self.screen = screen
		self.screen_size = self.screen.get_size()
		self.target_size = self.get_target_size(self.screen_size,self.virtual_size)
		self.screen_start = self.get_start(self.target_size,self.screen_size)
		self.font_scale *= math.sqrt(self.target_size[0] ** 2 + self.target_size[1] ** 2)
		self.bitmap = pygame.surface.Surface(self.target_size)
		self.bitmap_text = pygame.surface.Surface(self.target_size,pygame.SRCALPHA)
		self.custom_fonts = self.font_parse(self.parser.fonts)
		self.page_cache = {}
		self.font_cache = {}
		self.image_cache = {}
	def font_parse(self,custom_fonts):
		fonts = {}
		for font in custom_fonts:
			fonts[font["name"]] = font
		return fonts
	def font_get(self,font,size):
		if (font,size) in self.font_cache:
			return self.font_cache[(font,size)]
		else:
			font = pygame.font.SysFont(font, size)
			self.font_cache[(font,size)] = font
			return font
	def font_get_custom(self,font,size):
		if (font,size) in self.font_cache:
			return self.font_cache[(font,size)]
		else:
			font = pygame.font.Font(font, size)
			self.font_cache[(font,size)] = font
			return font
	def font(self,font,size,bold=False,italic=False):
		size = round(self.font_scale * size)
		if font in self.custom_fonts:
			font_info = self.custom_fonts[font]
			match (bold,italic):
				case (True,True):
					if font_info["both"]:
						font = self.font_get_custom(font_info["both"],size)
					elif font_info["bold"]:
						font = self.font_get_custom(font_info["bold"],size)
					elif font_info["italic"]:
						font = self.font_get_custom(font_info["italic"],size)
					else:
						font = self.font_get_custom(font_info["regular"],size)
				case (True,False):
					if font_info["bold"]:
						font = self.font_get_custom(font_info["bold"],size)
					else:
						font = self.font_get_custom(font_info["regular"],size)
				case (False,True):
					if font_info["italic"]:
						font = self.font_get_custom(font_info["italic"],size)
					else:
						font = self.font_get_custom(font_info["regular"],size)
				case (False,False):
					font = self.font_get_custom(font_info["regular"],size)
			if bold and not font_info["bold"]:
				font.set_bold(True)
			else:
				font.set_bold(False)
			if italic and not font_info["italic"]:
				font.set_italic(True)
			else:
				font.set_italic(False)
		else:
			font = self.font_get(font,size)
			font.set_bold(bold)
			font.set_italic(italic)
		return font
	def warp_position(self,pos):
		if pos[0] >= 0:
			x = pos[0]
		else:
			x = self.target_size[0] - pos[0]
		if pos[1] >= 0:
			y = pos[1]
		else:
			y = self.target_size[1] - pos[1]
		return x, y
	def render_component(self,component):
		match component["type"]:
			case "text":
				self.bitmap_text.fill((0,0,0,0))
				adj_x, adj_y = component["position"]
				adj_x = round(adj_x * self.target_size[0])
				adj_y = round(adj_y * self.target_size[1])
				x = 0
				y = 0
				height = 0
				width = 0
				line_height = 0
				for part in component["content"]:
					if part["text"] == "":
						continue
					elif part["text"] == "\n":
						x = 0
						if line_height:
							y += line_height
						else:
							y += part["size"]
						line_height = 0
						continue
					elif part["text"] == "\t":
						x += part["size"] * self.tab_size
						continue
					elif part["text"] == " ":
						x += part["size"]
						continue
					font = self.font(part["font"],part["size"],part["bold"],part["italic"])
					rendered_text = font.render(part["text"], True, part["color"])
					self.bitmap_text.blit(rendered_text, (x, y))
					line_height = max(line_height,rendered_text.get_height())
					x += rendered_text.get_width()
					width = max(width,x)
					height += line_height
				center_x = width // 2
				center_y = height // 2
				x, y = adj_x, adj_y
				match component["adjust"].lower():
					case "center" | "c":
						x -= center_x
						y -= center_y
					case "ne" | "en":
						x -= width
					case "sw" | "ws":
						y -= height
					case "se" | "es":
						x -= width
						y -= height
					case "n":
						x -= center_x
					case "s":
						x -= center_x
					case "w":
						x -= center_x
						y -= height
					case "e":
						x -= width
						y -= center_y
				self.bitmap_text.set_alpha((component["alpha"] * 255))
				self.bitmap.blit(self.bitmap_text,(x,y))
			case "image":
				adj_x, adj_y = component["position"]
				adj_x = round(adj_x * self.target_size[0])
				adj_y = round(adj_y * self.target_size[1])
				image = self.image_load(component["src"])
				size = component["size"]
				if size[0] == 0 and size[1] == 0:
					width, height = (1, 1)
				elif size[0] == 0 and size[1] != 0:
					height = size[1]
					width = size[1] * image.get_width() / image.get_height()
					width *= self.target_size[1]
					height *= self.target_size[1]
				elif size[0] != 0 and size[1] == 0:
					width = size[0]
					height = size[0] * image.get_height() / image.get_width()
					width *= self.target_size[0]
					height *= self.target_size[0]
				else:
					width, height = size
					width *= self.target_size[0]
					height *= self.target_size[1]
				scaled = pygame.transform.scale(image,(width,height))
				x, y = adj_x, adj_y
				self.bitmap.blit(scaled,(x,y))
	def image_load(self,src):
		if src in self.image_cache:
			return self.image_cache[src]
		else:
			image = pygame.image.load(src)
			self.image_cache[src] = image
			return image
	def render(self,index):
		print("Render",index)
		components,background,overlay = self.pages[abs(index) % self.length]
		self.bitmap.fill(self.bitmap_color)
		for component in background:
			self.render_component(component)
		for component in components:
			self.render_component(component)
		for component in overlay:
			self.render_component(component)
		page = pygame.surface.Surface(self.target_size)
		page.blit(self.bitmap, (0, 0))
		return page
	def render_all(self):
		for index in range(self.length):
			self.render(index)
	def inject_alpha(self,color,alpha):
		return (color[0],color[1],color[2],int(alpha))
	def switch(self,index):
		index = abs(index) % self.length
		if index not in self.page_cache:
			self.page_cache[index] = self.render(index)
		self.draw(index, self.page_cache[index])
	def draw(self,index,surface):
		self.screen.fill("black")
		self.screen.blit(surface,self.screen_start)

src = "2.xml"

page = PageXMLParser.from_file(src)
page.parse()
print('Document Name:',page.meta_name)

target_size = (0,0)

flag = 0

if target_size[0] * target_size[1] == 0:
	flag |= pygame.FULLSCREEN

pygame.init()
screen = pygame.display.set_mode(target_size,flag)
print(screen.get_size())
clock = pygame.time.Clock()
running = True

render = PXMLRender(page, screen)
index = 0

first = True
# 主循环
while running:
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
		if event.type == pygame.KEYUP:
			match event.scancode:
				case 79:  # Next
					index += 1
					render.switch(index)
				case 80:  # Prev
					index -= 1
					render.switch(index)
				case 21:  # Reload
					render.reload()
					render.switch(index)
				case 20:
					running = False
	pygame.display.update()
	clock.tick(30)  # 限制 FPS 到 30
	if first:
		first = False
		print('Render first page')
		render.switch(index)
pygame.quit()

