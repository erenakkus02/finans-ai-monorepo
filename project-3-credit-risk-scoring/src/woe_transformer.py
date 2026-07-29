import numpy as np
import pandas as pd

class WoETransformer:
    """
    Sürekli ve kategorik değişkenleri bileyip (binning)
    WoE ve IV değerlerini hesaplayan ve dönüştüren transformer.
    """
    def __init__(self, cols_to_transform: list, n_bins: int = 5):
        self.cols_to_transform = cols_to_transform
        self.n_bins = n_bins
        self.woe_maps = {} # Her kolonun WoE eşleme tablosu
        self.iv_values = {} # Her kolonun Bilgi Değeri (IV)

    def _calculate_woe_iv(self, df: pd.DataFrame, col: str, target_col: str):
        # 1. Veriyi gruplara ayır (Sürekli değişkenler için qcut, kategorik için grup bazlı)
        # qcut: Eşit sayıda veri barındıran n_bins adet aralık oluşturur
        if df[col].dtype in [np.float64, np.int32, np.int64]:
            # Tekrar eden değerler varsa duplicate hatasını önlemek için rank metodunu kullanıyoruz
            bins = pd.qcut(df[col].rank(method='first'), q=self.n_bins, labels=False)
            # Her bir bin numarasının hangi değer aralığına denk geldiğini kaydetmek için sınırları alıyoruz
            boundaries = pd.qcut(df[col], q=self.n_bins, retbins=True, duplicates='drop')[1]
        else:
            bins = df[col]
            boundaries = None

        # 2. İyi (Good: 0) ve Kötü (Bad: 1) müşteri sayısını bul
        temp = pd.DataFrame({
            'bin': bins,
            'target': df[target_col]
        })
        
        # Her gruptaki Good ve Bad sayılarını çekelim
        stats = temp.groupby('bin')['target'].agg(
            total='count',
            bad='sum'
        ).reset_index()
        stats['good'] = stats['total'] - stats['bad']

        # Sıfıra bölme hatasını önlemek için küçük bir düzeltme (Laplace Smoothing) ekliyoruz
        stats['bad'] = stats['bad'].replace(0, 0.5)
        stats['good'] = stats['good'].replace(0, 0.5)

        total_goods = stats['good'].sum()
        total_bads = stats['bad'].sum()

        # 3. WoE ve IV Hesaplama
        stats['pct_good'] = stats['good'] / total_goods
        stats['pct_bad'] = stats['bad'] / total_bads
        stats['woe'] = np.log(stats['pct_good'] / stats['pct_bad'])
        
        # IV Formülünün uygulanması
        stats['iv'] = (stats['pct_good'] - stats['pct_bad']) * stats['woe']

        col_iv = stats['iv'].sum()
        self.iv_values[col] = col_iv

        # Eşleme sözlüğünü kaydet
        woe_map = dict(zip(stats['bin'], stats['woe']))
        
        self.woe_maps[col] = {
            'map': woe_map,
            'is_numeric': boundaries is not None,
            'boundaries': boundaries
        }

    def fit(self, df: pd.DataFrame, target_col: str):
        """
        Her bir kolon için WoE haritalarını ve IV değerlerini hesaplar.
        """
        for col in self.cols_to_transform:
            self._calculate_woe_iv(df, col, target_col)
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Ham veri çerçevesini alır ve değerleri hesaplanan WoE değerleriyle değiştirir.
        """
        df_out = df.copy()
        for col in self.cols_to_transform:
            mapping_info = self.woe_maps[col]
            woe_map = mapping_info['map']
            
            if mapping_info['is_numeric']:
                # Test verisi dönüştürülürken eğitimdeki sınırlar (boundaries) kullanılmalı!
                boundaries = mapping_info['boundaries']
                # Veriyi eğitimdeki sınırlara göre bölüyoruz
                bins = pd.cut(df_out[col], bins=boundaries, labels=False, include_lowest=True)
                # Sınır dışı kalan (NaN) değerleri en yakın bin ile dolduruyoruz
                bins = bins.fillna(0).astype(int)
                df_out[col] = bins.map(woe_map)
            else:
                df_out[col] = df_out[col].map(woe_map)
                
            # Eğer eşleşmeyen değer çıkarsa (NaN) nötr değer olan 0.0 atıyoruz
            df_out[col] = df_out[col].fillna(0.0)
            
        return df_out

if __name__ == "__main__":
    # Test edelim
    train_df = pd.read_csv("data/train_credit_data.csv")
    cols = ['age', 'income', 'debt_to_income', 'emp_length', 'loan_intent']
    
    transformer = WoETransformer(cols_to_transform=cols)
    transformer.fit(train_df, 'default')
    
    # IV değerlerini yazdırarak en tahminci özellikleri görelim
    print("Özellik Bilgi Değerleri (Information Value - IV):")
    for col, iv in sorted(transformer.iv_values.items(), key=lambda x: x[1], reverse=True):
        print(f" - {col}: {iv:.4f}")