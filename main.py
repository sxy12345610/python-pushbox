"""
推箱子(Sokoban)游戏
版本: 1.0
作者: AI Assistant
日期: 2026-06-16

游戏说明:
   经典的推箱子游戏，玩家需要将所有箱子推到目标点上即可获胜。
   使用方向键或WASD键控制玩家移动，按R键重新开始，ESC键退出。
"""

import pygame
import sys
from enum import Enum
from typing import List, Tuple, Optional

# ============================================================================
# 常量定义
# ============================================================================

# 窗口设置
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60
TITLE = "推箱子 (Sokoban)"

# 元素大小
TILE_SIZE = 50

# 颜色定义 (RGB格式)
COLOR_WALL = (85, 85, 85)       # 深灰色 - 墙壁
COLOR_FLOOR = (238, 238, 238)   # 浅灰色 - 地板
COLOR_BOX = (139, 69, 19)       # 棕色 - 箱子
COLOR_TARGET = (0, 255, 0)      # 绿色 - 目标点
COLOR_BOX_ON_TARGET = (0, 0, 255)  # 蓝色 - 箱子在目标点上
COLOR_PLAYER = (255, 0, 0)      # 红色 - 玩家

# 字体颜色
COLOR_TEXT = (0, 0, 0)          # 黑色 - 文字
COLOR_WIN_TEXT = (255, 0, 0)    # 红色 - 胜利文字

# 地图元素枚举
class TileType(Enum):
    """地图元素类型枚举"""
    FLOOR = 0      # 地板
    WALL = 1       # 墙壁
    TARGET = 2     # 目标点
    BOX = 3        # 箱子
    PLAYER = 4     # 玩家
    BOX_ON_TARGET = 5  # 箱子在目标点上
    PLAYER_ON_TARGET = 6  # 玩家在目标点上(本游戏不常用)


# ============================================================================
# 地图类
# ============================================================================

class Map:
    """
    地图管理类
    负责地图数据的加载、解析和边界验证
    """

    def __init__(self, map_data: List[List[int]]):
        """
        初始化地图

        Args:
            map_data: 二维数组，表示地图布局
        """
        self.data = [row[:] for row in map_data]  # 深拷贝地图数据
        self.height = len(map_data)
        self.width = len(map_data[0]) if self.height > 0 else 0

    def get_tile(self, x: int, y: int) -> Optional[int]:
        """
        获取指定位置的地图元素

        Args:
            x: 列索引
            y: 行索引

        Returns:
            地图元素值，如果超出边界则返回None
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.data[y][x]
        return None

    def set_tile(self, x: int, y: int, tile_type: int) -> bool:
        """
        设置指定位置的地图元素

        Args:
            x: 列索引
            y: 行索引
            tile_type: 地图元素类型

        Returns:
            设置是否成功
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            self.data[y][x] = tile_type
            return True
        return False

    def is_wall(self, x: int, y: int) -> bool:
        """
        检查指定位置是否为墙壁

        Args:
            x: 列索引
            y: 行索引

        Returns:
            是否为墙壁
        """
        return self.get_tile(x, y) == TileType.WALL.value

    def is_floor(self, x: int, y: int) -> bool:
        """
        检查指定位置是否为可移动区域(地板或目标点)

        Args:
            x: 列索引
            y: 行索引

        Returns:
            是否为可移动区域
        """
        tile = self.get_tile(x, y)
        return tile in [TileType.FLOOR.value, TileType.TARGET.value]

    def is_target(self, x: int, y: int) -> bool:
        """
        检查指定位置是否为目标点

        Args:
            x: 列索引
            y: 行索引

        Returns:
            是否为目标点
        """
        return self.get_tile(x, y) == TileType.TARGET.value


# ============================================================================
# 玩家类
# ============================================================================

class Player:
    """
    玩家类
    负责玩家的位置管理和移动逻辑
    """

    def __init__(self, x: int, y: int):
        """
        初始化玩家位置

        Args:
            x: 列索引
            y: 行索引
        """
        self.x = x
        self.y = y

    def move(self, dx: int, dy: int) -> None:
        """
        移动玩家

        Args:
            dx: 水平移动距离
            dy: 垂直移动距离
        """
        self.x += dx
        self.y += dy

    def get_position(self) -> Tuple[int, int]:
        """
        获取玩家当前位置

        Returns:
            (列索引, 行索引)
        """
        return (self.x, self.y)


# ============================================================================
# 箱子类
# ============================================================================

class Box:
    """
    箱子类
    负责箱子的位置管理
    """

    def __init__(self, x: int, y: int):
        """
        初始化箱子位置

        Args:
            x: 列索引
            y: 行索引
        """
        self.x = x
        self.y = y

    def move(self, dx: int, dy: int) -> None:
        """
        移动箱子

        Args:
            dx: 水平移动距离
            dy: 垂直移动距离
        """
        self.x += dx
        self.y += dy

    def get_position(self) -> Tuple[int, int]:
        """
        获取箱子当前位置

        Returns:
            (列索引, 行索引)
        """
        return (self.x, self.y)


# ============================================================================
# UI类
# ============================================================================

class UI:
    """
    用户界面类
    负责游戏界面的绘制和显示
    """

    def __init__(self, screen: pygame.Surface):
        """
        初始化UI

        Args:
            screen: Pygame屏幕对象
        """
        self.screen = screen
        self.font = pygame.font.Font(None, 36)
        self.win_font = pygame.font.Font(None, 72)

    def draw_tile(self, x: int, y: int, color: Tuple[int, int, int]) -> None:
        """
        绘制单个地图格子

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
            color: 填充颜色
        """
        rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, (200, 200, 200), rect, 1)

    def draw_wall(self, x: int, y: int) -> None:
        """
        绘制墙壁

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
        """
        self.draw_tile(x, y, COLOR_WALL)

    def draw_floor(self, x: int, y: int) -> None:
        """
        绘制地板

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
        """
        self.draw_tile(x, y, COLOR_FLOOR)

    def draw_target(self, x: int, y: int) -> None:
        """
        绘制目标点

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
        """
        self.draw_tile(x, y, COLOR_FLOOR)
        # 绘制目标点标记(绿色圆形)
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        pygame.draw.circle(self.screen, COLOR_TARGET, (center_x, center_y), TILE_SIZE // 4)

    def draw_box(self, x: int, y: int, on_target: bool = False) -> None:
        """
        绘制箱子

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
            on_target: 箱子是否在目标点上
        """
        color = COLOR_BOX_ON_TARGET if on_target else COLOR_BOX
        self.draw_tile(x, y, color)
        # 添加3D效果边框
        rect = pygame.Rect(x + 2, y + 2, TILE_SIZE - 4, TILE_SIZE - 4)
        pygame.draw.rect(self.screen, (255, 255, 255), rect, 2)

    def draw_player(self, x: int, y: int) -> None:
        """
        绘制玩家

        Args:
            x: 屏幕x坐标
            y: 屏幕y坐标
        """
        self.draw_tile(x, y, COLOR_PLAYER)
        # 绘制玩家标记(白色圆形)
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        pygame.draw.circle(self.screen, (255, 255, 255), (center_x, center_y), TILE_SIZE // 4)

    def draw_steps(self, steps: int) -> None:
        """
        绘制步数信息

        Args:
            steps: 当前步数
        """
        text = self.font.render(f"步数: {steps}", True, COLOR_TEXT)
        self.screen.blit(text, (WINDOW_WIDTH - 120, 20))

    def draw_win_message(self, steps: int) -> None:
        """
        绘制胜利消息

        Args:
            steps: 游戏步数
        """
        # 创建半透明黑色遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))

        # 绘制主标题 "You Win!"
        text = self.win_font.render("You Win!", True, COLOR_WIN_TEXT)
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 40))

        # 绘制标题背景框
        bg_rect = text_rect.inflate(60, 30)
        pygame.draw.rect(self.screen, (255, 255, 255), bg_rect)
        pygame.draw.rect(self.screen, COLOR_WIN_TEXT, bg_rect, 4)
        self.screen.blit(text, text_rect)

        # 绘制副标题 "步数: X"
        subtitle = self.font.render(f"完成步数: {steps}", True, (0, 0, 0))
        subtitle_rect = subtitle.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))
        self.screen.blit(subtitle, subtitle_rect)

        # 绘制提示文字
        hint = self.font.render("按 R 键重新开始", True, (100, 100, 100))
        hint_rect = hint.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 70))
        self.screen.blit(hint, hint_rect)


# ============================================================================
# 游戏类
# ============================================================================

class Game:
    """
    游戏主逻辑类
    负责游戏初始化、更新、渲染和事件处理
    """

    # 预设地图数据
    # 0: 地板, 1: 墙壁, 2: 目标点, 3: 箱子, 4: 玩家
    MAP_DATA = [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 0, 0, 0, 0, 1],
        [1, 0, 3, 0, 1, 0, 3, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 0, 1, 1, 1, 0, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 3, 0, 0, 0, 3, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 2, 1],
        [1, 4, 0, 0, 0, 0, 2, 2, 2, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ]

    def __init__(self):
        """
        初始化游戏
        """
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.ui = UI(self.screen)
        self.reset_game()

    def reset_game(self) -> None:
        """
        重置游戏状态
        """
        # 创建地图
        self.map = Map(self.MAP_DATA)

        # 解析地图数据，找到玩家和箱子的初始位置
        self.boxes: List[Box] = []
        self.player: Optional[Player] = None

        for y, row in enumerate(self.MAP_DATA):
            for x, tile in enumerate(row):
                if tile == TileType.PLAYER.value:
                    self.player = Player(x, y)
                    # 将玩家位置在地图上设为地板
                    self.map.set_tile(x, y, TileType.FLOOR.value)
                elif tile == TileType.BOX.value:
                    self.boxes.append(Box(x, y))
                    # 将箱子位置在地图上设为地板
                    self.map.set_tile(x, y, TileType.FLOOR.value)

        # 游戏状态
        self.steps = 0
        self.won = False
        self.key_pressed = {}  # 按键状态，用于防抖

    def handle_events(self) -> None:
        """
        处理游戏事件
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_game()
            elif event.type == pygame.KEYDOWN:
                self.key_pressed[event.key] = True
                self.handle_key_down(event.key)
            elif event.type == pygame.KEYUP:
                self.key_pressed[event.key] = False

    def handle_key_down(self, key: int) -> None:
        """
        处理按键按下事件

        Args:
            key: 按键代码
        """
        if self.won:
            # 胜利状态下只响应重新开始和退出
            if key == pygame.K_r:
                self.reset_game()
            elif key == pygame.K_ESCAPE:
                self.quit_game()
            return

        # 方向键和WASD键映射
        direction_map = {
            pygame.K_UP: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_RIGHT: (1, 0),
            pygame.K_w: (0, -1),
            pygame.K_s: (0, 1),
            pygame.K_a: (-1, 0),
            pygame.K_d: (1, 0),
        }

        if key in direction_map:
            dx, dy = direction_map[key]
            self.move_player(dx, dy)
        elif key == pygame.K_r:
            self.reset_game()
        elif key == pygame.K_ESCAPE:
            self.quit_game()

    def move_player(self, dx: int, dy: int) -> None:
        """
        移动玩家，包含碰撞检测

        Args:
            dx: 水平移动距离
            dy: 垂直移动距离
        """
        if not self.player:
            return

        new_x = self.player.x + dx
        new_y = self.player.y + dy

        # 检查是否碰到墙壁
        if self.map.is_wall(new_x, new_y):
            return

        # 检查是否碰到箱子
        box_to_move = self.get_box_at(new_x, new_y)
        if box_to_move:
            # 尝试推动箱子
            box_new_x = new_x + dx
            box_new_y = new_y + dy

            # 检查箱子是否能被推动(目标位置是否为地板且无其他箱子)
            if not self.map.is_floor(box_new_x, box_new_y):
                return
            if self.get_box_at(box_new_x, box_new_y):
                return

            # 推动箱子
            box_to_move.move(dx, dy)

        # 移动玩家
        self.player.move(dx, dy)
        self.steps += 1

        # 检查胜利条件
        self.check_win()

    def get_box_at(self, x: int, y: int) -> Optional[Box]:
        """
        获取指定位置的箱子

        Args:
            x: 列索引
            y: 行索引

        Returns:
            该位置的箱子对象，如果不存在则返回None
        """
        for box in self.boxes:
            if box.x == x and box.y == y:
                return box
        return None

    def check_win(self) -> None:
        """
        检查胜利条件：所有箱子都在目标点上
        """
        for box in self.boxes:
            if not self.map.is_target(box.x, box.y):
                return
        self.won = True

    def update(self) -> None:
        """
        更新游戏状态
        """
        pass

    def render(self) -> None:
        """
        渲染游戏画面
        """
        # 清屏
        self.screen.fill((0, 0, 0))

        # 计算地图偏移量(居中显示)
        map_pixel_width = self.map.width * TILE_SIZE
        map_pixel_height = self.map.height * TILE_SIZE
        offset_x = (WINDOW_WIDTH - map_pixel_width) // 2
        offset_y = (WINDOW_HEIGHT - map_pixel_height) // 2

        # 绘制地图
        for y in range(self.map.height):
            for x in range(self.map.width):
                screen_x = offset_x + x * TILE_SIZE
                screen_y = offset_y + y * TILE_SIZE
                tile = self.map.get_tile(x, y)

                if tile == TileType.WALL.value:
                    self.ui.draw_wall(screen_x, screen_y)
                elif tile == TileType.FLOOR.value:
                    self.ui.draw_floor(screen_x, screen_y)
                elif tile == TileType.TARGET.value:
                    self.ui.draw_target(screen_x, screen_y)

        # 绘制箱子
        for box in self.boxes:
            screen_x = offset_x + box.x * TILE_SIZE
            screen_y = offset_y + box.y * TILE_SIZE
            on_target = self.map.is_target(box.x, box.y)
            self.ui.draw_box(screen_x, screen_y, on_target)

        # 绘制玩家
        if self.player:
            screen_x = offset_x + self.player.x * TILE_SIZE
            screen_y = offset_y + self.player.y * TILE_SIZE
            self.ui.draw_player(screen_x, screen_y)

        # 绘制步数
        self.ui.draw_steps(self.steps)

        # 绘制胜利消息
        if self.won:
            self.ui.draw_win_message(self.steps)

        # 更新显示
        pygame.display.flip()

    def quit_game(self) -> None:
        """
        安全退出游戏
        """
        pygame.quit()
        sys.exit()

    def run(self) -> None:
        """
        游戏主循环
        """
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)


# ============================================================================
# 主程序入口
# ============================================================================

if __name__ == "__main__":
    game = Game()
    game.run()
