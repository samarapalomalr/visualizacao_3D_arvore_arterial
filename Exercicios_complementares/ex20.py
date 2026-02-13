import matplotlib.pyplot as plt

class Vertex:
    def __init__(self, x, y, is_intersection=False):
        self.x = x
        self.y = y
        self.is_intersection = is_intersection
        self.entry = False
        self.visited = False
        self.neighbor = None  # ponteiro para vértice correspondente

def point_inside_polygon(x, y, poly):
    """Ray casting para verificar se ponto está dentro do polígono"""
    count = 0
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        xi, yi = poly[i].x, poly[i].y
        xj, yj = poly[j].x, poly[j].y
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            count += 1
    return count % 2 == 1

def line_intersect(p1, p2, q1, q2):
    """Retorna ponto de interseção entre dois segmentos, ou None"""
    x1, y1 = p1.x, p1.y
    x2, y2 = p2.x, p2.y
    x3, y3 = q1.x, q1.y
    x4, y4 = q2.x, q2.y

    denom = (y4 - y3)*(x2 - x1) - (x4 - x3)*(y2 - y1)
    if denom == 0:
        return None
    ua = ((x4 - x3)*(y1 - y3) - (y4 - y3)*(x1 - x3)) / denom
    ub = ((x2 - x1)*(y1 - y3) - (y2 - y1)*(x1 - x3)) / denom
    if 0 <= ua <= 1 and 0 <= ub <= 1:
        ix = x1 + ua*(x2 - x1)
        iy = y1 + ua*(y2 - y1)
        return Vertex(ix, iy, is_intersection=True)
    return None

def insert_intersections(subject, clip):
    """Insere vértices de interseção e classifica Entry/Exit"""
    for i, s_v in enumerate(subject):
        s_next = subject[(i + 1) % len(subject)]
        for j, c_v in enumerate(clip):
            c_next = clip[(j + 1) % len(clip)]
            inter = line_intersect(s_v, s_next, c_v, c_next)
            if inter:
                inter.entry = not point_inside_polygon(inter.x, inter.y, clip)
                inter_s = Vertex(inter.x, inter.y, True)
                inter_c = Vertex(inter.x, inter.y, True)
                inter_s.entry = inter.entry
                inter_c.entry = inter.entry
                inter_s.neighbor = inter_c
                inter_c.neighbor = inter_s
                subject.insert(i + 1, inter_s)
                clip.insert(j + 1, inter_c)

def build_clipped_polygon(subject, clip):
    """Constrói o polígono recortado"""
    result = []
    for v in subject:
        v.visited = False
    for v in clip:
        v.visited = False

    for v in subject:
        if not v.is_intersection or v.visited or not v.entry:
            continue
        path = []
        current = v
        on_subject = True
        while True:
            current.visited = True
            path.append((current.x, current.y))
            if current.is_intersection:
                current = current.neighbor
                on_subject = not on_subject
            poly = subject if on_subject else clip
            idx = poly.index(current)
            current = poly[(idx + 1) % len(poly)]
            if current.visited:
                break
        result.append(path)
    return result

def draw_polygons(subject, clip, result):
    """Desenha os polígonos usando matplotlib"""
    def plot_poly(poly, color):
        xs = [v.x for v in poly] + [poly[0].x]
        ys = [v.y for v in poly] + [poly[0].y]
        plt.plot(xs, ys, color=color, linewidth=2)
    
    plot_poly(subject, 'blue')
    plot_poly(clip, 'red')
    for r in result:
        xs, ys = zip(*r)
        xs += (r[0][0],)
        ys += (r[0][1],)
        plt.plot(xs, ys, color='green', linewidth=2)
    
    plt.axis('equal')
    plt.show()

# --- Exemplo de uso ---
subject = [Vertex(0,0), Vertex(4,0), Vertex(4,4), Vertex(0,4)]  # quadrado
hole = [Vertex(1,1), Vertex(1,3), Vertex(3,3), Vertex(3,1)]      # buraco anti-horário
subject += hole

clip = [Vertex(2,-1), Vertex(5,2), Vertex(5,5), Vertex(2,3)]     # polígono recortador

insert_intersections(subject, clip)
result = build_clipped_polygon(subject, clip)
draw_polygons(subject, clip, result)






