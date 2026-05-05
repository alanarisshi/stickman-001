import pygame
import random
import math

# 初始化Pygame
pygame.init()

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)

# 游戏窗口尺寸
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('火柴人热血格斗 - 鼠标左键攻击')

# 设置中文字体
def get_chinese_font(size):
    try:
        font = pygame.font.SysFont('SimHei', size)
        test_surface = font.render('测', True, BLACK)
        return font
    except:
        try:
            font = pygame.font.SysFont('Microsoft YaHei', size)
            return font
        except:
            return pygame.font.Font(None, size)

def normalized(v):
    """返回单位向量"""
    x, y = v
    length = math.hypot(x, y)
    if length == 0:
        return (0, 0)
    return (x / length, y / length)

# 火柴人基类（支持方向性挥拳）
class Stickman:
    def __init__(self, x, y, health, attack_power, speed, defense, color):
        self.x = x
        self.y = y
        self.health = health
        self.max_health = health
        self.attack_power = attack_power
        self.speed = speed
        self.defense = defense
        self.color = color
        self.attack_cooldown = 0
        self.attack_anim = 0          # 动画剩余帧数
        self.attack_dir = (1, 0)       # 攻击方向单位向量

    def move(self, dx, dy):
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        if 0 <= new_x <= WIDTH - 20 and 0 <= new_y <= HEIGHT - 20:
            self.x = new_x
            self.y = new_y

    def attack(self, target, direction=None):
        """攻击目标，direction为攻击方向（单位向量），用于动画"""
        damage = self.attack_power - target.defense
        if damage > 0:
            target.health -= damage
        if direction is not None:
            self.attack_dir = direction
        self.start_attack_anim()

    def start_attack_anim(self):
        self.attack_anim = 6   # 动画6帧

    def update_anim(self):
        if self.attack_anim > 0:
            self.attack_anim -= 1

    def is_alive(self):
        return self.health > 0

    def update_cooldown(self):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    def draw_health_bar(self):
        bar_width = 20
        bar_height = 4
        bar_x = self.x
        bar_y = self.y - 6
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        health_ratio = self.health / self.max_health
        current_width = int(bar_width * health_ratio)
        if current_width > 0:
            pygame.draw.rect(screen, GREEN, (bar_x, bar_y, current_width, bar_height))

    def draw(self):
        center_x = self.x + 10
        head_y = self.y + 5
        body_start_y = self.y + 12
        body_end_y = self.y + 22
        arm_y = self.y + 16
        leg_end_y = self.y + 30

        # 头部
        pygame.draw.circle(screen, self.color, (center_x, head_y), 6, 2)
        pygame.draw.circle(screen, WHITE, (center_x, head_y), 5)
        pygame.draw.circle(screen, BLACK, (center_x - 3, head_y - 1), 1)
        pygame.draw.circle(screen, BLACK, (center_x + 3, head_y - 1), 1)
        pygame.draw.arc(screen, BLACK, (center_x - 4, head_y - 2, 8, 6), 0.1, 3.0, 1)

        # 身体
        pygame.draw.line(screen, self.color, (center_x, body_start_y), (center_x, body_end_y), 2)

        # 手臂绘制（根据动画状态和攻击方向绘制）
        if self.attack_anim > 0:
            # 攻击动画：右臂沿 attack_dir 方向伸出，左臂正常下垂
            dir_x, dir_y = self.attack_dir
            # 拳头终点：从肩膀位置偏移 18 像素（手臂更长）
            punch_x = center_x + int(dir_x * 18)
            punch_y = arm_y + int(dir_y * 18)
            # 绘制攻击手臂（粗线）
            pygame.draw.line(screen, self.color, (center_x, arm_y), (punch_x, punch_y), 3)
            # 左臂保持原样（轻微向下）
            pygame.draw.line(screen, self.color, (center_x, arm_y), (center_x - 7, arm_y + 2), 2)
            # 冲击特效（黄圈）
            pygame.draw.circle(screen, YELLOW, (punch_x, punch_y), 5)
            pygame.draw.circle(screen, ORANGE, (punch_x, punch_y), 2)
        else:
            # 正常手臂
            pygame.draw.line(screen, self.color, (center_x, arm_y), (center_x - 7, arm_y + 2), 2)
            pygame.draw.line(screen, self.color, (center_x, arm_y), (center_x + 7, arm_y + 2), 2)

        # 腿
        pygame.draw.line(screen, self.color, (center_x, body_end_y), (center_x - 5, leg_end_y), 2)
        pygame.draw.line(screen, self.color, (center_x, body_end_y), (center_x + 5, leg_end_y), 2)

        self.draw_health_bar()

    def get_rect(self):
        return pygame.Rect(self.x, self.y, 20, 20)


# 三种火柴人类型（血量减半）
class AttackStickman(Stickman):
    def __init__(self, x, y):
        super().__init__(x, y, 50, 10, 5, 3, RED)   # 原100 → 50

class AgileStickman(Stickman):
    def __init__(self, x, y):
        super().__init__(x, y, 40, 5, 10, 2, GREEN) # 原80 → 40

class DefenseStickman(Stickman):
    def __init__(self, x, y):
        super().__init__(x, y, 60, 3, 4, 8, BLUE)   # 原120 → 60


# 障碍物
class Obstacle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
    def draw(self):
        pygame.draw.rect(screen, GRAY, (self.x, self.y, self.width, self.height))
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
    def is_colliding(self, stickman):
        return stickman.get_rect().colliderect(self.get_rect())


# 陷阱
class Trap:
    def __init__(self, x, y, damage):
        self.x = x
        self.y = y
        self.damage = damage
        self.active = True
    def draw(self):
        if self.active:
            pygame.draw.rect(screen, ORANGE, (self.x, self.y, 20, 20))
    def get_rect(self):
        return pygame.Rect(self.x, self.y, 20, 20)
    def is_triggered(self, stickman):
        return self.active and stickman.get_rect().colliderect(self.get_rect())
    def affect(self, stickman):
        if self.active:
            stickman.health -= self.damage
            self.active = False


# 废弃工厂场景
class FactoryScene:
    def __init__(self, player=None, enemies=None):
        self.obstacles = []
        self.generate_obstacles(player, enemies)
    def generate_obstacles(self, player=None, enemies=None):
        max_attempts = 100
        for _ in range(10):
            for attempt in range(max_attempts):
                x = random.randint(0, WIDTH - 50)
                y = random.randint(0, HEIGHT - 50)
                width = random.randint(20, 70)
                height = random.randint(20, 70)
                rect = pygame.Rect(x, y, width, height)
                if player and rect.colliderect(player.get_rect()):
                    continue
                if enemies:
                    overlap = False
                    for e in enemies:
                        if rect.colliderect(e.get_rect()):
                            overlap = True
                            break
                    if overlap:
                        continue
                overlap_other = False
                for obs in self.obstacles:
                    if rect.colliderect(obs.get_rect()):
                        overlap_other = True
                        break
                if overlap_other:
                    continue
                self.obstacles.append(Obstacle(x, y, width, height))
                break
    def check_collision(self, stickman, new_x=None, new_y=None):
        test_rect = pygame.Rect(new_x, new_y, 20, 20) if (new_x is not None and new_y is not None) else stickman.get_rect()
        for obs in self.obstacles:
            if test_rect.colliderect(obs.get_rect()):
                return True
        return False
    def draw(self):
        for obs in self.obstacles:
            obs.draw()


# 古老遗迹场景
class RuinsScene:
    def __init__(self):
        self.traps = []
        self.generate_traps()
    def generate_traps(self):
        for _ in range(5):
            x = random.randint(0, WIDTH - 20)
            y = random.randint(0, HEIGHT - 20)
            damage = random.randint(5, 15)
            self.traps.append(Trap(x, y, damage))
    def check_trap(self, stickman):
        for trap in self.traps:
            if trap.is_triggered(stickman):
                trap.affect(stickman)
    def draw(self):
        for trap in self.traps:
            trap.draw()


# 游戏主类
class Game:
    def __init__(self):
        self.player_stickman = None
        self.current_scene = None
        self.enemies = []
        self.time_limit = 60
        self.current_time = 0
        self.player_score = 0
        self.font_small = get_chinese_font(24)
        self.font_medium = get_chinese_font(36)
        self.font_large = get_chinese_font(48)
        self.font_title = get_chinese_font(72)
        self.speed_factor = 0.4          # 原0.6改为0.4，敌人速度进一步放慢

    def show_start_menu(self):
        clock = pygame.time.Clock()
        factory_btn = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 - 60, 300, 80)
        ruins_btn = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 + 60, 300, 80)
        selected = None
        while selected is None:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if factory_btn.collidepoint(event.pos):
                        selected = 'factory'
                    elif ruins_btn.collidepoint(event.pos):
                        selected = 'ruins'
            screen.fill(WHITE)
            title = self.font_title.render('火柴人热血格斗', True, BLACK)
            screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
            pygame.draw.rect(screen, GRAY, factory_btn)
            pygame.draw.rect(screen, GRAY, ruins_btn)
            f_text = self.font_medium.render('废弃工厂', True, WHITE)
            r_text = self.font_medium.render('古老遗迹', True, WHITE)
            screen.blit(f_text, (factory_btn.x + (factory_btn.width - f_text.get_width())//2,
                                 factory_btn.y + (factory_btn.height - f_text.get_height())//2))
            screen.blit(r_text, (ruins_btn.x + (ruins_btn.width - r_text.get_width())//2,
                                 ruins_btn.y + (ruins_btn.height - r_text.get_height())//2))
            tip = self.font_small.render('点击按钮选择场景', True, BLACK)
            screen.blit(tip, (WIDTH//2 - tip.get_width()//2, HEIGHT - 50))
            pygame.display.flip()
            clock.tick(30)
        return selected

    def choose_character(self):
        return AttackStickman(50, 50)

    def generate_enemies(self):
        enemies = []
        for _ in range(5):
            t = random.randint(0, 2)
            x = random.randint(100, WIDTH - 100)
            y = random.randint(100, HEIGHT - 100)
            if t == 0:
                e = AttackStickman(x, y)
            elif t == 1:
                e = AgileStickman(x, y)
            else:
                e = DefenseStickman(x, y)
            if self.player_stickman and e.get_rect().colliderect(self.player_stickman.get_rect()):
                e.x = (e.x + 50) % (WIDTH - 20)
                e.y = (e.y + 50) % (HEIGHT - 20)
            enemies.append(e)
        return enemies

    def apply_speed_factor_to_enemies(self):
        """应用速度系数（使敌人更慢）"""
        for e in self.enemies:
            e.speed = max(1, int(e.speed * self.speed_factor))

    def respawn_enemies(self):
        self.enemies = self.generate_enemies()
        self.apply_speed_factor_to_enemies()

    def update(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        # 更新冷却和动画
        self.player_stickman.update_cooldown()
        self.player_stickman.update_anim()
        for e in self.enemies:
            e.update_cooldown()
            e.update_anim()

        # 玩家移动 (WASD)
        keys = pygame.key.get_pressed()
        dx = dy = 0
        if keys[pygame.K_w]: dy = -1
        if keys[pygame.K_s]: dy = 1
        if keys[pygame.K_a]: dx = -1
        if keys[pygame.K_d]: dx = 1
        if dx != 0 or dy != 0:
            new_x = self.player_stickman.x + dx * self.player_stickman.speed
            new_y = self.player_stickman.y + dy * self.player_stickman.speed
            if 0 <= new_x <= WIDTH-20 and 0 <= new_y <= HEIGHT-20:
                if not (hasattr(self.current_scene, 'check_collision') and self.current_scene.check_collision(self.player_stickman, new_x, new_y)):
                    self.player_stickman.x = new_x
                    self.player_stickman.y = new_y

        # 玩家攻击改为鼠标左键（且需要冷却）
        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0] and self.player_stickman.attack_cooldown == 0:
            # 获取鼠标位置，计算攻击方向
            mouse_x, mouse_y = pygame.mouse.get_pos()
            player_center = (self.player_stickman.x + 10, self.player_stickman.y + 10)
            dir_vec = (mouse_x - player_center[0], mouse_y - player_center[1])
            dir_unit = normalized(dir_vec) if dir_vec != (0,0) else (1,0)
            for enemy in self.enemies[:]:
                if abs(self.player_stickman.x - enemy.x) < 40 and abs(self.player_stickman.y - enemy.y) < 40:
                    self.player_stickman.attack(enemy, dir_unit)
                    if not enemy.is_alive():
                        self.enemies.remove(enemy)
                        self.player_score += 10
            self.player_stickman.attack_cooldown = 15

        # 陷阱检测
        if isinstance(self.current_scene, RuinsScene):
            self.current_scene.check_trap(self.player_stickman)

        # 敌人移动与攻击
        for enemy in self.enemies:
            # 移动（随机方向）
            if random.choice([True, False]):
                dx_e = random.choice([-1,0,1])
                dy_e = 0
            else:
                dx_e = 0
                dy_e = random.choice([-1,0,1])
            if dx_e != 0 or dy_e != 0:
                nx = enemy.x + dx_e * enemy.speed
                ny = enemy.y + dy_e * enemy.speed
                if 0 <= nx <= WIDTH-20 and 0 <= ny <= HEIGHT-20:
                    if not (hasattr(self.current_scene, 'check_collision') and self.current_scene.check_collision(enemy, nx, ny)):
                        enemy.x = nx
                        enemy.y = ny
            # 敌人攻击（指向玩家）
            if abs(self.player_stickman.x - enemy.x) < 40 and abs(self.player_stickman.y - enemy.y) < 40:
                if enemy.attack_cooldown == 0:
                    enemy_center = (enemy.x + 10, enemy.y + 10)
                    player_center = (self.player_stickman.x + 10, self.player_stickman.y + 10)
                    dir_vec = (player_center[0] - enemy_center[0], player_center[1] - enemy_center[1])
                    dir_unit = normalized(dir_vec) if dir_vec != (0,0) else (1,0)
                    enemy.attack(self.player_stickman, dir_unit)
                    enemy.attack_cooldown = 30

        # 波次刷新
        if len(self.enemies) == 0:
            self.respawn_enemies()

        # 时间与死亡判定
        self.current_time += 1
        time_out = self.current_time >= self.time_limit * 60
        player_dead = not self.player_stickman.is_alive()
        return time_out or player_dead

    def draw(self):
        screen.fill(WHITE)
        self.current_scene.draw()
        self.player_stickman.draw()
        for enemy in self.enemies:
            enemy.draw()

        remaining = max(0, self.time_limit - self.current_time // 60)
        time_text = self.font_medium.render(f'时间: {remaining}', True, BLACK)
        score_text = self.font_medium.render(f'分数: {self.player_score}', True, BLACK)
        screen.blit(time_text, (10, 10))
        screen.blit(score_text, (10, 50))

        pygame.display.flip()

    def run(self):
        scene = self.show_start_menu()
        self.player_stickman = self.choose_character()
        self.enemies = self.generate_enemies()
        self.apply_speed_factor_to_enemies()

        if scene == 'factory':
            self.current_scene = FactoryScene(self.player_stickman, self.enemies)
        else:
            self.current_scene = RuinsScene()

        clock = pygame.time.Clock()
        game_over = False
        while not game_over:
            game_over = self.update()
            self.draw()
            clock.tick(60)

        screen.fill(WHITE)
        go_text = self.font_large.render('游戏结束', True, BLACK)
        final_text = self.font_medium.render(f'最终分数: {self.player_score}', True, BLACK)
        screen.blit(go_text, (WIDTH//2 - go_text.get_width()//2, HEIGHT//2 - 80))
        screen.blit(final_text, (WIDTH//2 - final_text.get_width()//2, HEIGHT//2))
        pygame.display.flip()
        pygame.time.wait(3000)
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()