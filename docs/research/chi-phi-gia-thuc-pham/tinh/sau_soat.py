# Thêm sau khi có người soát (25/12/2026); chỉ dùng để thu hẹp lời khẳng định, không để nâng bậc.
gc='thêm sau khi có người soát'
ch=lambda *z:[x for x in ten if any(y in x for y in z)]
E.append(('2023_11','2023-11',ch(*HU,*DN),[])); E.append(('2024_10','2024-10',ch(*HU,*DN),ch(*HN,*HP,*TN))); mo=[pd.Period(e[1],'M') for e in E]
for b_ in (0,1):
    v=[hs(TP,t,e[2],e[3],0,b_) for e,t in zip(E,mo)]; ghi(f'S_bao_bay_dot_{b_}',np.nanmean(v),'điểm %',f'như p19_bao_cong_don_{b_}, thêm lũ Huế – Đà Nẵng 11/2023 và bão 10/2024','2020-10..2025-11',7,np.nanmin(v),np.nanmax(v),'đợt thấp nhất, cao nhất',gc)
q2('S_gao_2012_6_2023',6,'2012-01','2023-06'); so[-1]['ghi_chu']=gc
Tx=[pd.Period(q,'Q') for q in ('2022Q1','2022Q2','2022Q3')]; cp2=cp.copy(); cp2[Tx]=np.nan
b,V,n=ols(cp2,[dF,dF.shift(1)]); x,e=tong(b,V,[0,1],10); ghi('S_xang_bo_2022',x,'điểm cho +10%','như p18_xang_chiphi, bỏ ba quý đầu 2022',k,n,x-e,x+e,'90% Newey-West',gc)
