# KAGGRICTULTURE - NOTES (đọc từ source kaggriculture.py v1.32.7 + docs)

## Facts chính từ source code (ĐÃ KIỂM CHỨNG)
- Board 10x10, 4 quadrant 5x5. quadrant(x,y) = ("N" if y<5 else "S")+("W" if x<5 else "E"). NW mở từ đầu.
- Shed access tiles: (4,4),(5,4),(4,5),(5,5). Farmer spawn mỗi ngày = (4,4). Shed không phải tile.
- BUY_LAND order: NE $1000, SW $2000, SE $4000 (thứ tự cố định LAND_ORDER).
- 720 turns = 30 ngày x 24h. day = step//24.
- **Action turn CUỐI CÙNG được xử lý = step 718 (day 29, hour 22)** vì `step >= episodeSteps-2` set DONE ngay trong interpreter sau khi xử lý market. Step 719 trở đi không chạy (env.done). => Mọi thứ phải bán xong trước hour 22 ngày 29.
- CROPS: {crop: seed, first_yield_day, max_yield_day, interval, max_yield, ongoing}
  - WHEAT 10/2/4/-/6, CARROT 20/2/3/-/4, TOMATO 50/8/8/1/4(ongoing), STRAWBERRY 100/10/10/2/4(ongoing), MELON 80/10/12/-/6
  - One-time: yield_units bắt đầu = 1 khi trồng. WATER trong window [(max_yield_day+1)//2 .. max_yield_day] +1 (fertilized +2), cap max_yield.
  - WHEAT window 2-4, CARROT window 2-3, MELON window 6-12 (cap đạt age 10).
  - Ongoing (TOMATO/STRAWBERRY): tại daily refresh, days_since_first%interval==0 -> +1 (x2 nếu fertilized AND watered hôm đó). Cap max_yield productions.
- PLANT mới: consecutive_unwatered=1 => PHẢI tưới ngay trong ngày trồng (turn kế tiếp) không thì chết đêm đó.
- Ongoing crop production xảy ra ở daily refresh (cuối ngày) => yield có sẵn từ sáng hôm sau.
- ANIMALS: GOOSE{300,COOP,4,1,4,EGG}, COW{400,PASTURE,8,2,6,MILK}, SHEEP{500,PASTURE,6,3,6,WOOL}
  - Production tại refresh: placed_day + first_yield, cách interval ngày, +1 (+pending_care_bonus nếu fed).
  - FEED tốn 1 WHEAT từ INVENTORY của unit (không phải shed!) => phải PICKUP WHEAT từ shed trước.
  - Animal mới placed: consecutive_unfed=0 sống sót ngày đầu không ăn. 2 ngày ko ăn -> trốn (mất).
  - CARE: nếu fed+cared -> pending_care_bonus+1 (dồn, trả hết ở production kế tiếp). Goose care đều = 2 trứng/ngày! Cow = 3 sữa/2 ngày, Sheep = 4 lông/3 ngày.
  - fertilizer_available=True mỗi refresh cho mọi animal còn sống; COLLECT_FERTILIZER lấy 1, KHÔNG dồn.
- Market: I0=10000. Giá = f(inventory). SELL báo giá tại inventory hiện tại (từng unit một, lockstep với đối thủ). $1 floor: bán giá $1 không tăng inventory.
  - Đường "above" (oversupply): WHEAT log0.2 (rất thoải mái), EGG log0.2 (thoải mái), FERT linear 0.2/unit, CARROT sqrt0.7, TOMATO sqrt0.6, MILK linear1.6, WOOL sq3.2 (sập nhanh), MELON sq3.6 (sập nhanh).
  - Giá trị tích lũy: bán ~120 melon => giá cuối ~$106 (avg ~200). 350 fert => avg ~$70. 600 trứng => avg ~$39 (vẫn lời). WOOL/MILK sập nếu bán nhiều.
  - BUY_PRODUCT chỉ WHEAT/FERTILIZER.
- Town: step 0 town center consume 1 mỗi product (trừ fert). Shops unlock ngày 3,6,9... max 8 instances; mỗi shop consume 1/product mỗi 4 turns (shop 1-product x2).
- HIRE cost = fib(n_hires_today): 1,1,2,3,5,8,13,21,34,55... RẺ VÔ LÝ. Hand spawn ô shed ít người nhất, biến mất cuối ngày. Inventories cuối ngày -> shed (overflow MẤT).
- Atomic PLANT: nếu tổng PLANT 1 crop trong turn > số seed => TẤT CẢ PLANT crop đó bị drop. Phải giới hạn số PLANT mỗi turn <= seeds.
- Shed cap 100 (ko tính seeds). BUY_ANIMAL fail nếu shed full.
- Invalid action = silent no-op (an toàn khi thử).
- Weed spawn 0.005/ô trống/đêm; DIG dọn.
- Market orders max 10/turn (bị drop thầm lặng nếu thừa). Atomic (HIRE, BUY_LAND) xử lý trước trong slot của nó.

## Chiến lược v1
CORE: Geese (egg+fert, đường cong giá mềm) + WHEAT (feed + bán) + CARROT early + MELON 1 wave (15 ô NE, ngày 3-6) + vài COW/SHEEP early. BÁN FERT HÀNG NGÀY (nguồn tiền lớn: ~350 fert cả mùa).
- Day 0: BUY_LAND NE, HIRE 2, BUY_SEED WHEAT 8 + CARROT 10, BUY_ANIMAL GOOSE 2. Tiền khởi điểm 3000.
- Zone: NW y0-1 = 10 coops ngỗng; NW còn lại crops (tránh 4 ô shed). NE y0-2 melon wave rồi replant wheat. SW pasture (4 cow, 3 sheep) + crops. SE crops.
- Giữ (4,4),(5,4),(4,5),(5,5) TRỐNG (hub shed).
- Hire target: d0:2, d1:3, d2:4, d3+:6, d28+:2 (guard tiền).
- Geese mua 2/ngày từ d1 tới <12 con; COW 1/ngày từ d4 (<4); SHEEP từ d6 (<3). Dừng mua animal: goose d<=22, cow d<=20, sheep d<=21.
- Cutoff trồng: wheat d<=25, carrot d<=26, melon 3<=d<=19 (thực tế 3-6). Day 28-29 ko trồng/mua. Day 29: chỉ chăm+bán.
- Feed buffer shed: WHEAT giữ = animals*3, thừa bán. Nếu thiếu và có animal chưa ăn -> BUY_PRODUCT WHEAT.
- Bán: mỗi turn bán bớt (egg<=10, fert<=4, melon<=3, carrot<=12, milk<=3, wool<=2, wheat phần thừa buffer). Giá hồi phục chậm nên spread sales.
- Fert chỉ BÁN, không dùng (bán ~$100 >> lợi +$50 từ bón cây).
- Endgame day 29 hour>=18: SELL ALL shed mỗi turn.

## Kiến trúc agent (main.py, 1 file, stdlib only)
- Module-level state S, reset khi obs["step"]==0.
- Mỗi turn: scan tiles -> job list (prio: 0 water/feed critical, 1 water/feed thường, 2 harvest chín, 3 plant, 4 collect fert, 5 harvest animal, 6 care, 7 dig weed, 8 build/place) -> gán unit gần nhất chưa rảnh -> unit đang làm task: tại chỗ thì action, ko thì move 1 bước (Manhattan, ưu tiên trục delta lớn).
- Feed: unit cần WHEAT trong inv; nếu =0 và shed còn -> task PICKUP WHEAT 6 tại shed tile trước.
- Place animal: 2 pha (PICKUP animal tại shed -> PLACE tại structure).
- Market builder mỗi turn (<=10 orders, ưu tiên BUY_LAND/HIRE/BUY_SEED sáng, SELL cả ngày).
- try/except toàn bộ -> fallback PASS.
- Giới hạn PLANT per crop per turn <= seeds hiện có (atomic validation).

## Testing
- Lệnh: python test_local.py (tự viết) - chạy main.py vs starter/random/pass nhiều seed, in reward.
- `pip install -U kaggle-environments` đã có 1.32.7.
- Submit: kaggle competitions submit kaggriculture -f main.py -m "v1" (cần kaggle credentials + đã accept rules).

## Log tiến độ
- [x] Đọc docs + source, viết notes
- [ ] Viết main.py v1
- [ ] Test vs starter/random
- [ ] Submit

## Debug findings v1/v2 (step snapshots)
- v2: day 0 tiêu \ (4 hire, 5 goose, NE land \, carrot seeds) -> \ còn lại.
- BUG1: carrot KHÔNG BAO GIỜ được harvest (đến day 4-28 vẫn nằm ruộng). Task round-robin + claimed sai: unit nhận task xa, di chuyển, turn sau task list thay đổi -> ko bao giờ xong.
- BUG2: geese kẹt trong shed cả game (khong place) vi PLACE_GOOSE task bị bỏ qua / không có wheat feed (khong mua wheat upfront).
- BUG3: WATER task score thấp hơn harvest của crop chưa chín -> ngày nào cũng water lại, ko harvest.
- KẾT LUẬN: cần kiến trúc per-tile composite action (1 task/tile), assignment nearest-first mỗi turn, daily-start PICKUP wheat.

## Chiến lược v5 (chốt)
GOOSE EMPIRE: ~20 geese. Thu nhập chính: FERTILIZER (1/con/ngày, bán ~\-100) + EGG (care+feed = 2 trứng/ngày ~\).
- 20 goose x ~20 ngày: ~400 fert (~\) + ~400 egg (~\) = gross ~\, wheat feed ~\ -> net ~\.
MELON WAVE: 15 tiles NE, trồng day 2-4, thu day 12-13, ~90 melon bán rải \-250 ~\.
Crops phụ: carrot day 0-8, wheat filler + feed day 9+.
- Land: NE day 0 (\), SW ~day 8, SE ~day 16.
- Hire: 2 tay day0, target 9 units từ day 2+ (giá fib rẻ).
- Bán theo price-threshold: fert>=55, egg>=35, melon>=120, carrot luôn. Day 28-29 sell all.
- Ko dùng FERTILIZE (bán), ko tomato/strawberry, ko cow/sheep (goose thống trị: rẻ hơn, trứng hàng ngày với CARE).
- Cutoff: plant wheat<=25, carrot<=26, melon<=18; mua goose<=day16.
- Harvest ages: wheat 4, carrot 3, melon 10 (code maxday=12 nhưng water chỉ có ích đến age 10).
- Melon sites NE y1-3; coop NW y0-1 + NE y0 + SW y5 (20 coop).

## Debug v3 findings
- BUG GỐC v3: _state["goals"] chỉ lưu tag (bỏ crop meta) -> unit có stale PLANT goal -> tr[4] IndexError -> except -> full PASS. Giải thích mọi thứ đứng yên từ day 1.
- BUG2: geese không place vì phải đi vòng shed PICKUP; PLACE_GOOSE hoạt động nhưng chậm do walk.
- v6 fixes: lưu full tuple goal; cap ducks/coops 15 = đúng GOOSE_TILES (y0 x0-9, y1 x0-4); MELON_TILES x5-9 y1-3; retire carrots sau day 9, wheat chính; bán fert/egg ngay; day0 budget: HIRE2, LAND NE, MELON8, CARROT12, WHEATprod8, GOOSE2 = ~2680/3000.

## v8 BƯỚC NGOẶT: 14519 vs 3690 (+10829)
Fixes chính: market budget tracking đúng thứ tự; PLANT (melon/carrot/wheat) ưu tiên trước BUILD_COOP; harvest prio 0; goose tiles = NW north strip 15.

## Benchmark v8
- vs starter: avg 14718 (thắng 3/3 seed)
- vs random: avg 15350 (thắng 3/3 seed)

## Trace v8 (seed=1): nguon thu toan bo
- geese KHONG BAO GIO dat (can money>650 ma day 0-12 chi co 200-500; sau day 12 het window).
- Thu nhap: melon day 12-13 (~\.8k), sau do wheat/carrot rotation ~\. Total 16k.
- Weed 15-28 (ko sao vi xa trung tam).
- BUILD_COOP = FREE (ko ton tien) -> goose empire chi ton \/con + wheat feed.
- v10 plan: day 13+ mua 2 goose/ngay den 15 con, choi den day 24; feed = BUY_PRODUCT WHEAT (~\-30) + PICKUP.
  Output: 15 fert/ngay x ~\ + 15 egg×2 (care) x ~\ >> phi. Net uoc +\.

## Benchmark v10: vs starter avg 22737 (thang 3/3), vs random 22645. +18k vs v8.
## Tich luyen v11: 15 geese tu day 13 (sau melon payout ~8k), CARE daily (egg x2), 10 hands.

## v12-14 trace: BUY_ANIMAL n=3 hoat dong (day 13 shedGOOSE=15) nhung KHONG ai PLACE vi:
- 15 coop xong day 12, geese arrive day 13 - phai den coop de PLACE, phia SHED ADD nal (4,4) nen 15 cage chi gan trung tam ma chaos
- Fix: dedicated unit (farmer/main = unit0) lien tuc PLACE/pickup geese khi stal; dung WATERBE re-pickup=WHEAT PICKUP de doc clean.
- melon wave co lac dap dung. DAY TIEN COOP: build coops ngay day 1-6 (khi melon dang plant).

## PLAN v14: PHUC SINH v10 (22758 -> max ben ch ve) nhung LOAI GOOSE FARM VI no challegun.

## Step v17 day13-29 (seed 1): 13405 cuoi.
- Day 13 melon +5200, geese mua day 13-16 (7/8/7), day 17 du 15 geese.
- Day 15-16 units van tame nhie'n: barn a: WAR + melon HARE gest jan. Bien: 10-14 units day 13-16 = min so speed.
- Netto: 10-14 is shortest. Michael's nenss is all 2-day 14 early ok, geese adn HARE 1 day 13.
- v18 fixes: goose wave previously (day 9), 5 pizza day13; BARB WAVE: day 1 NE bu'yland.

## Benchmark hien tai v16/v17 (6 seed):
- vs starter: avg 17534, win 6/6 (14.3k-18.9k)
- vs random: avg 18430, win 6/6
- Vanilla goose 4-7 day 13-22, PLACERS=3, HIRE 6 ground.

## Kaggle auth: kaggle.json cua hykhangg đưa 401 (token luc cu requires regen at kaggle.com/settings/api).
## => User can cap nhat token truoc luu submission.

## v19 BREAKTHROUGH: avg 20948 vs starter (6/6), avg 22210 vs random. Variance treb nhieu (17.8-22.9k).
## Key fixes: task priority FEED(1)<WATER/FERT(2), no SW/SE land, melon wave 2 day 4-5 (money>1800).

## Final v19 status:
- avg vs starter 23754 (19.6-25.5k), vs random 24543, selfplay OK (validation se nhoi rung).
- Geese: 15 con day 14, song to day 27 (tu 15->11), feed = wheat_stored >= goose*4 buffer.
- COLLECT_FERTILIZER prio=1 (thay 2) -> fert ban dau hoa' (day 15: 6, day 16: 10...).
- Land: chi NW+NE. Ko mua SW/SE.
- DAY 27+: geese che't dan (12->5 day 29, day 27 het hired). Option: keep wheat buffer day27-29 = 45 (15 geese x 3).
