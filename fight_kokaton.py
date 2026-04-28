import math
import os
import random
import sys
import time
import pygame as pg


WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5 # 爆弾の数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """

    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
            self.dire = sum_mv
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """

    def __init__(self, bird: "Bird"):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        self.img = pg.image.load(f"fig/beam.png")
        self.rct = self.img.get_rect()
        # Birdインスタンスから継承
        self.rct.centery = bird.rct.centery
        self.rct.left = bird.rct.right
        self.vx, self.vy = bird.dire[0], bird.dire[1]
        # 位置補正はいったん無効化
        # self.rct.centerx = bird.rct.centerx + bird.rct.width * self.vx / 5
        # self.rct.centerx = bird.rct.centery + bird.rct.height * self.vy / 5
        self.img = pg.transform.rotozoom(self.img, math.degrees(math.atan2(-self.vy, self.vx)), 1)

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)


class Bomb:
    """
    爆弾に関するクラス
    """

    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2 * rad, 2 * rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)

        
class Explosion:
    """
    爆発エフェクトのためのクラス
    """
    def __init__(self, bomb: Bomb, screen: pg.Surface, time: int):
        self.life = time
        self.surface_list = [pg.image.load("./fig/explosion.gif"), pg.image.load("./fig/explosion.gif")]
        self.surface_rct_list: list[pg.Rect] = []
        for surface in self.surface_list:
            pg.transform.flip(self.surface_list[0], True, True)
            surface_rct = surface.get_rect()
            surface_rct.center = bomb.rct.center
            self.surface_rct_list.append(surface_rct)
        self.surface = self.surface_list[0]
    
    def update(self, screen: pg.Surface):
        """
        爆弾の爆発エフェクトを表示させます。
        引数:
        screen: pg.Surface 画面のSurface
        """
        self.life -= 1
        if self.life > 0:
            self.surface = self.surface_list[0]
            screen.blit(self.surface, self.surface_rct_list[0])
            self.surface = self.surface_list[1]
            screen.blit(self.surface, self.surface_rct_list[1])
            



class Score:
    """
    スコア表示のためのクラス
    """
    def __init__(self, screen:pg.Surface):
        self.point = 0
        self.font = pg.font.SysFont(None, 30)
        self.surface = self.font.render(f"Score: {str(self.point)}", 0, (0, 0, 255))
        self.rect = self.surface.get_rect()
        
    def update(self, screen: pg.Surface):
        """スコア表示を更新します。

        Args:
            screen (pg.Surface): 画面となるSurfaceを入力します。
        """
        self.surface = self.font.render(f"Score: {str(self.point)}", 0, (0, 0, 255))
        screen.blit(self.surface, (100, HEIGHT-50))


def main():
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    bird = Bird((300, 200))
    # bomb = Bomb((255, 0, 0), 10)
    bombs = [Bomb((255, 0, 0), 10) for b in range(NUM_OF_BOMBS)]
    beams: list[Beam] = []
    clock = pg.time.Clock()
    score = Score(screen)
    explosions: list[Explosion] = []
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
              # スペースキー押下でBeamクラスのインスタンス生成
                beams.append(Beam(bird))
        screen.blit(bg_img, [0, 0])

        for bomb in bombs:
            if bird.rct.colliderect(bomb.rct):
                bird.change_img(8, screen)
                font = pg.font.Font(None, 80)
                text = font.render("GAME OVER", True, (255, 0, 0))
                screen.blit(text, [WIDTH//2-text.width//2, HEIGHT//2-text.height//2])
                pg.display.update()
                time.sleep(1)
                return

        for i, bomb in enumerate(bombs):
            for beam in beams:
                if bomb is not None:
                    if bomb.rct.colliderect(beam.rct):
                        explosions.append(Explosion(bomb, screen, 10))
                        bomb = None
                        bombs[i] = None
                        beam = None
                        bird.change_img(6, screen)
                        score.point += 1
                        pg.display.update()
                    # はみ出たら消す
                    elif beam.rct.x >= WIDTH or beam.rct.y >= HEIGHT:
                        beams.remove(beam)
                    
        
        bombs = [b for b in bombs if b is not None]
        beams = [beam for beam in beams if beam is not None]
        explosions = [explosion for explosion in explosions if explosion.life > 0]


        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)

        for beam in beams:
            beam.update(screen)

        for bomb in bombs:
            bomb.update(screen)
            
        for explosion in explosions:
            explosion.update(screen)

        score.update(screen)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
